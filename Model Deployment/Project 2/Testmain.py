from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

#test0 -> make sure root api response works
def test_root():
        response = client.get("/")
        assert response.status_code == 200
        assert response.json() == {"output":{"path":"root ('/')","message":"API is working"}}

#test1 -> Test for a valid prediction request
def test_valid_prediction_request():
        response = client.get("/predict/delays", 
                              params={
                                        "destination_airport": "ABE",
                                        "depart_time": "11:30",
                                        "arrival_time": "11:50"
                                     }
                              )
        assert response.status_code == 200


#test2 -> Test an invalid airport
def test_invalid_airport():
        response = client.get("/predict/delays", 
                              params={
                                        "destination_airport": "143",
                                        "depart_time": "11:30",
                                        "arrival_time": "11:50"
                                     }
                              )
        assert response.status_code == 404

#test3 -> Test an invalid departure time
def test_invalid_departure_time():
        response = client.get("/predict/delays", 
                              params={
                                        "destination_airport": "ABE",
                                        "depart_time": "50:30",
                                        "arrival_time": "11:50"
                                     }
                              )
        assert response.status_code == 400

#test4 -> Test an invalid arrival time
def test_invalid_arrival_time():
        response = client.get("/predict/delays", 
                              params={
                                        "destination_airport": "ABE",
                                        "depart_time": "11:30",
                                        "arrival_time": "34:50"
                                     }
                              )
        assert response.status_code == 400