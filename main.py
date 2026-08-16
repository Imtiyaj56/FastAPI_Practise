from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
import json

app = FastAPI()

#----------------------- Pydantic Model -------------------------------

class Patient(BaseModel):
    id: Annotated[str, Field(..., description='ID Of Patient', examples=['P001'])]
    name: Annotated[str, Field(..., description='Name Of Patient')]
    city: Annotated[str, Field(..., description='City Where Patient Live')]
    age: Annotated[int, Field(..., gt=0, le=120, description='Age Of The Patient')]
    gender: Annotated[Literal['male', 'female', 'others'], Field(..., description='Gender Of The Patient')]
    height: Annotated[float, Field(..., gt=0, description='Height Of Patient In Meter')]
    weight: Annotated[float, Field(..., gt=0, description='Weigjt Of Patient In KG')]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight/(self.height**2),2)
        return bmi

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return 'Underweight'
        elif self.bmi < 25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Overweight'
        else:
            return 'Obese'

# For Put Method 
class Patient_Update(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(gt=0, le=120, default=None)]
    gender: Annotated[Optional[Literal['male', 'female', 'others']], Field(default=None)]
    height: Annotated[Optional[float], Field(gt=0, default=None)]
    weight: Annotated[Optional[float], Field(gt=0, default=None)]


#----------------------Utilities Functions-------------------------------

#loading data from json file, it will be in dict      
def load_data():
    with open('patient.json', 'r') as f:
        data = json.load(f)
    return data  #In Dictionary Form

#converting dict into json file (reverse of above)
def save_data(data):
    with open('patient.json', 'w') as f:
        json.dump(data, f)

#----------------------------Creating EndPoints-------------------------------

@app.get('/')
def hello():
    return {'message': 'Patient Management System API'}

@app.get('/about')
def about():
    return {'message': 'Fully Functional API to Manage Your Patient Records.'}

@app.get('/view')
def view():
    data = load_data() #In Dictionary Form
    return data


#path parameters
@app.get('/patient/{patient_id}')
def view_patient(patient_id: str = Path(..., description='ID Of The Patient', examples='P001')):
    #load all patients
    data = load_data() #In Dictionary Form

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail='Patient Not Found.')


#query parameters
@app.get('/sort')
def sort_patient(sort_by: str = Query(..., description='Sort On Basis Of Height, Weight ' \
'and BMI'), order: str = Query('asc', description='Sort In Asc or Dsc Order')):

    valid_fields = ['height', 'weight', 'bmi']
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f'Invalid Field, Select From {valid_fields}')
    if order not in ['asc', 'dsc']:
        raise HTTPException(status_code=400, detail=f'Invalid Order, Select From asc and dsc')

    data = load_data() #In Dictionary Form

    sort_order = True if order=='dsc' else False
    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)

    return sorted_data


#post method -> for creating new patient.
@app.post('/create')
def create_patient(patient: Patient):

    # load existing data
    data = load_data()  #In Dictionary Form

    # check if patient already exist, if exist raise error
    if patient.id in data:
        raise HTTPException(status_code=400, detail='Patient Already Exist')
    
    #if new patient, add it to database
    '''converting pydantic model(object) into dict(bcz data is in dict form) this process is called dumping, and excluding id bcz id is just key but not part of data, and storing that data into existing data base on id. ex -> P007 : name, age, gender....'''
    data[patient.id] = patient.model_dump(exclude=['id'])   #dumping and adding it to existing data

    #save patient data into json from dict(using utility function)
    save_data(data)

    #telling client that your data is saved 
    return JSONResponse(status_code=201, content={'message': 'Patient Created Successfully.'})


#Put Method -> For Updating The Existing Data
@app.put('/edit/{patient_id}')
def update_patient(patient_id: str, new_data: Patient_Update):

    # load existing data
    data = load_data()  #In Dictionary Form

    # check if patient id exist in data, if not throw error
    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient Not Found')

    #if pateint is exist, and extract that specific data
    existing_patient_info = data[patient_id]   #In Dictionary Form

    #converting pydantic object(Patient_Update) into dict
    #exclude_unset=True --> only updates value which is set, and excludes others(they remains same)
    updated_patient_info = new_data.model_dump(exclude_unset=True)

    #putting updated info into existing data
    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value

    #sending updated data to Patient Pydantic Object to calculate computed Fields
    existing_patient_info['id'] = patient_id #adding patient id into dict
    patient_pydantic_obj = Patient(**existing_patient_info)   #pydantic Object Of updated dict

    #pydantic object --> dict
    existing_patient_info = patient_pydantic_obj.model_dump(exclude=['id'])

    #add updated dictionary to data(dict)
    data[patient_id] = existing_patient_info

    #save patient data into json from dict(using utility function)
    save_data(data)
    
    #telling client that your data is saved 
    return JSONResponse(status_code=201, content={'message': 'Patient Data Updated Successfully.'})


# Delete Method - To Delete the Data
@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):
    # load existing data
    data = load_data()  #In Dictionary Form

    # check if patient id exist in data, if not throw error
    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient Not Found')

    # if exist, delete that data
    del data[patient_id]

    #save patient data into json from dict(using utility function)
    save_data(data)

     #telling client that your data is saved 
    return JSONResponse(status_code=201, content={'message': 'Patient Data Deleted Successfully.'})










