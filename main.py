from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
import json


# Path is used for letting customers know how to use specific paths in docs end point, antey ippudu manam my docs page open chesthey ee function elaa use cheyaalo cheppochu akkada with examples

# HTTPException is used to raise exceptions if we get any errors and also we can say we use it for displaying status of our code

# query is used to get the valuesby providing some query parameters in the URL. It is used to filter the data based on the query parameters provided by the user.
app = FastAPI()


class Patient(BaseModel):
    id: Annotated[str, Field(..., description = 'ID of the patient in DB', examples = ["P001"])]
    name:Annotated[str, Field(..., description = 'Name of the patient', examples = ["John Doe"])]
    age: Annotated[int, Field(..., gt=0, lt=120, description = 'Age of the patient', examples = [30])]
    city: Annotated[str, Field(..., description = 'City of the patient', examples = ["New York"])]
    gender: Annotated[Literal['male', 'female', 'Other'], Field(..., description = 'Gender of the patient', examples = ["Male"])]
    height: Annotated[float, Field(..., gt=0,description = 'Height of the patient in meters', examples = [1.75])]
    weight: Annotated[float, Field(..., gt=0, description = 'Weight of the patient in kilograms', examples = [70.0])]


    @computed_field
    @property
    def bmi(self) -> float:
        bmi = self.weight/(self.height ** 2)
        return round(bmi, 2)

    @computed_field
    @property
    def verdict(self) -> str:
        bmi = self.bmi
        if bmi < 18.5:
            return "Underweight"
        elif 18.5 <= bmi < 24.9:
            return "Normal weight"
        elif 25 <= bmi < 29.9:
            return "Overweight"
        else:
            return "Obesity"


class PatientUpdate(BaseModel):
    name:Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0)]
    city: Annotated[Optional[str], Field(default=None)]
    gender: Annotated[Optional[Literal['male', 'female']], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]


def load_data():
    with open('patients.json', 'r') as f:
        data = json.load(f)
    return data 

def save_data(data):
    with open('patients.json', 'w') as f:
        json.dump(data, f)



@app.get("/")
def hello():
    return {"message": "Patient Data Management API."}

@app.get("/about")
def about():
    return {"message": "API to manage patient data and calculate BMI."}


@app.get('/view')
def view():
    data=load_data()

    return data

@app.get('/patient/{patient_id}')
def view_patient(patient_id:str = Path(..., description= 'ID of the patient in DB', examples = "P001")):
    # load all the patients
    data =load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code = 404, detail = 'Patient not found')


@app.get('/sort')
def sort_patients(sort_by: str = Query(..., description = 'sort on the basis of height, weight or BMI'), order: str = Query('asc',description='sort in asc or desc order')):
        valid_fields = ['height', 'weight', 'bmi']
        if sort_by not in valid_fields:
            raise HTTPException(status_code = 400, detail = f"Invalid field from {valid_fields}")
         
        if order not in ['asc', 'desc']:
            raise HTTPException(status_code = 400, detail = f"Invalid field selected between asc and desc")
        
        data = load_data()

        sort_order = True if order == 'desc' else False
        sorted_data = sorted(data.items(), key = lambda x: x[1].get(sort_by, 0), reverse = sort_order)

        return sorted_data

# Createing a new end point to add new patient to the database. We will use POST method to create a new patient. 
# We will use the Patient model to validate the data and then we will save the data to the database.
# For this we created a patient class to declare the fields of the patient using pydantic
# there we created 2 new fields bmi, verdict which user cannot add manually, which we add using computed_field decorator. 
# This will calculate the bmi and verdict based on the height and weight of the patient.
# this whole data will be dumped to a json file called patients.json. We will use this file to store the data of the patients.
@app.post('/create')
def create_patient(patient:Patient):
    # load existing data
    data = load_data()

    # check if the patient is already present in the data
    if patient.id in data:
        raise HTTPException(status_code = 400, detail = 'Patient already exists')

    # add new patient to the data base
    data[patient.id] = patient.model_dump(exclude = ['id'])

    save_data(data)

    return JSONResponse(status_code = 201, content = {'message': 'Patient created successfully', 'patient_id': patient.id})


@app.put('/edit/{patient_id}')
def update_patient(patient_id:str, patient_update:PatientUpdate):
    # load existing data
    data = load_data()

    # check if the patient is present in the data
    if patient_id not in data:
        raise HTTPException(status_code = 404, detail = 'Patient not found')

    existing_patient_info = data[patient_id]

    updated_patient_info = patient_update.model_dump(exclude_unset=True)
    # update the patient data
    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value

    ## existing_patient_info -> pydantic object -> updated bmi + verdict => pydantic object -> dict
    existing_patient_info['id'] = patient_id
    patient_pydantic_obj  = Patient(**existing_patient_info)

    existing_patient_info = patient_pydantic_obj.model_dump(exclude = ['id'])

    data[patient_id] = existing_patient_info

    save_data(data)

    return JSONResponse(status_code = 200, content = {'message': 'Patient updated successfully', 'patient_id': patient_id})


@app.delete('/delete/{patient_id}')
def delete_patient(patient_id:str):
    # load existing data
    data = load_data()

    # check if the patient is present in the data
    if patient_id not in data:
        raise HTTPException(status_code = 404, detail = 'Patient not found')

    # delete the patient from the data base
    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code = 200, content = {'message': 'Patient deleted successfully', 'patient_id': patient_id})