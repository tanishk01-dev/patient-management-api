# Patient Management System API

A small FastAPI app for viewing, filtering, creating and editing patient records stored in `patients.json`. BMI and a weight verdict are calculated automatically from height and weight.

## Run it
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
fastapi dev main.py --port 8001
```
Then open **http://127.0.0.1:8001/docs** to try every endpoint in the browser.

## Endpoints
| Method | Path | What it does |
|---|---|---|
| GET | `/` | health message |
| GET | `/about/patient-management-system` | about the API |
| GET | `/view` | all patients |
| GET | `/filter?city=&gender=&min_age=&max_age=` | filter patients (all optional) |
| POST | `/create` | add a patient (400 if the id exists) |
| PUT | `/edit/{patient_id}` | change any fields of a patient (404 if not found) |
| DELETE | `/delete/{patient_id}` | remove a patient (404 if not found) |

Example body for `POST /create`:
```json
{"id": "P006", "name": "Rahul Das", "city": "Delhi", "age": 25, "gender": "male", "height": 1.7, "weight": 65}
```

Example body for `PUT /edit/P001`, sending only the fields that change:
```json
{"age": 30}
```

See [ROADMAP.md](ROADMAP.md) for the FastAPI learning path this project follows.
