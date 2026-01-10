#!/usr/bin/env python
# coding: utf-8

# import statements
from fastapi import FastAPI, HTTPException, Depends
import json
import numpy as np
import pickle
from pydantic import BaseModel
import time

# Import the airport encodings file
f = open('airport_encodings.json')
 
# returns JSON object as a dictionary
airports = json.load(f)

def create_airport_encoding(airport: str, airports: dict) -> np.array:
    """
    create_airport_encoding is a function that creates an array the length of all arrival airports from the chosen
    departure aiport.  The array consists of all zeros except for the specified arrival airport, which is a 1.  

    Parameters
    ----------
    airport : str
        The specified arrival airport code as a string
    airports: dict
        A dictionary containing all of the arrival airport codes served from the chosen departure airport
        
    Returns
    -------
    np.array
        A NumPy array the length of the number of arrival airports.  All zeros except for a single 1 
        denoting the arrival airport.  Returns None if arrival airport is not found in the input list.
        This is a one-hot encoded airport array.

    """
    temp = np.zeros(len(airports))
    if airport in airports:
        temp[airports.get(airport)] = 1
        temp = temp.T
        return temp
    else:
        return None

# TODO:  write the back-end logic to provide a prediction given the inputs
# requires finalized_model.pkl to be loaded

with open('finalized_model.pkl','rb') as f:
    delay_model = pickle.load(f)

# the model must be passed a NumPy array consisting of the following:
# (polynomial order, encoded airport array, departure time as seconds since midnight, arrival time as seconds since midnight)
# the polynomial order is 1 unless you changed it during model training in Task 2
# YOUR CODE GOES HERE

def clock_to_seconds(clock:str): #determine if input is an int or str
    '''
    Parameters
    ----------
    clock: str
        time given in HH:MM 24 Hr format

    Returns
    -------
    integer
        Seconds that have passed since midnight
    '''
    try:
        clock_time = time.strptime(clock, '%H:%M')
    except ValueError:
        raise ValueError("Bad Time")
    
    sec_since_midnight = (clock_time.tm_hour*3600) + (clock_time.tm_min*60)

    return sec_since_midnight

# TODO:  write the API endpoints.
# YOUR CODE GOES HERE

#Create instance of FastAPI
app = FastAPI()

#Create request schema
class PredictionParameters(BaseModel):
    destination_airport: str
    depart_time: str
    arrival_time: str

#Simple Get Endpoint
@app.get('/')
def root():
    return {"output":{"path":"root ('/')","message":"API is working"}}

#Prediction Endpoint
@app.get("/predict/delays")
def delay_predict(request: PredictionParameters = Depends()):
    
    arrival_airport = request.destination_airport.upper()
    departure_time= request.depart_time
    arrival_time = request.arrival_time
    
    #check for validity before doing work
    #check airports
    if arrival_airport not in airports:
        raise HTTPException(status_code=404, detail = "Arrival airport is not found")

    #check times
    try:
        departure_time_sec = clock_to_seconds(departure_time)
    except ValueError:
        raise HTTPException(status_code=400, detail ="Invalid departure time. Check for 24-hr HH:MM format")
    
    try:
        arrival_time_sec = clock_to_seconds(arrival_time)
    except ValueError:
        raise HTTPException(status_code=400, detail ="Invalid arrival time. Check for 24-hr HH:MM format")
    
    #endcode airport
    encoded_airport = create_airport_encoding(arrival_airport, airports)

    #pass parameters into model
    inputs = np.concatenate(([1],encoded_airport,[departure_time_sec],[arrival_time_sec]))
    prediction = float(delay_model.predict([inputs])[0][0])

    #make user friendly
    pred_min = int(prediction)
    pred_sec = (prediction % 1)*60

    #return model output
    return {
             "Flight Details": {
                                "Arrival Airport":arrival_airport,
                                "Local Time of Departure":departure_time,
                                "Local Time of Arrival":arrival_time
                               }, 
            "Expected Departure Delay":f'{pred_min} minutes {pred_sec:.0f} seconds'
            }