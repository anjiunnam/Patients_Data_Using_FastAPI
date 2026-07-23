from fastapi import FastAPI, Path, HTTPException, Query
import json


# Path is used for letting customers know how to use specific paths in docs end point, antey ippudu manam my docs page open chesthey ee function elaa use cheyaalo cheppochu akkada with examples

# HTTPException is used to raise exceptions if we get any errors and also we can say we use it for displaying status of our code

# query is used to get the valuesby providing some query parameters in the URL. It is used to filter the data based on the query parameters provided by the user.
app = FastAPI()

def load_data():
    with open('patients.json', 'r') as f:
        data = json.load(f)
    return data 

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



