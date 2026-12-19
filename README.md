
# Deep Learning-Based Pneumonia Detection from Chest X-ray Images

## Project Information

- Student: Sulav Bhandari
- University: Wichita State University
- Course: CS 746
- Semester: Fall 2026

## 1. Project Overview

This project focuses on detecting pneumonia-related lung opacity from chest X-ray images using a Convolutional Neural Network (CNN).

The project includes data preprocessing, exploratory data analysis, model training, performance evaluation and a web application for demonstrating chest X-ray predictions.

This project is intended for educational and research purposes only.

## 2. Dataset

Processed RSNA Pneumonia Detection Dataset

https://www.kaggle.com/datasets/iamtapendu/rsna-pneumonia-processed-dataset

After removing duplicate patient IDs:

- Total images: 26,684
- Negative cases: 20,672
- Positive cases: 6,012

Dataset split:

- Training: 18,678 images
- Validation: 4,003 images
- Testing: 4,003 images

## 3. Model Training and Evaluation

The train_model.ipynb notebook contains data preprocessing, visualization, CNN training and model evaluation.

The CNN was trained with a maximum of 25 epochs. Early stopping ended training after 10 epochs.

Test results:

| Metric | Result |
|---|---:|
| Accuracy | 75.19% |
| Precision | 46.58% |
| Recall | 68.74% |
| Specificity | 77.07% |
| F1-score | 55.53% |
| ROC-AUC | 0.8076 |
| Test Loss | 0.5058 |

## 4. Project Structure

- backend/ - Django backend
- frontend/ - Next.js frontend
- model/ - Saved application model
- train_model.ipynb - Model training and evaluation notebook
- docker-compose.yml - Docker configuration
- README.md - Project documentation

## 5. Requirements

- Python 3.11
- Node.js 20.9 or later
- npm
- Docker (optional)

## 6. Backend Setup

From the project root, run:

```bash
python3.11 -m venv backend/.venv
backend/.venv/bin/python -m pip install --upgrade pip
backend/.venv/bin/python -m pip install -r backend/requirements.txt
```

For Apple Silicon Macs, if TensorFlow or NumPy compatibility issues occur, run:

```bash
backend/.venv/bin/python -m pip install "numpy==1.26.4" "tensorflow==2.16.2"
```

Set up the database and start the backend:

```bash
cd backend
.venv/bin/python manage.py migrate
.venv/bin/python manage.py init_admin
.venv/bin/python manage.py runserver 127.0.0.1:8000
```

## 7. Frontend Setup

Open another terminal from the project root and run:

```bash
cd frontend
npm ci
npm run dev
```

Open the application in a browser:

http://127.0.0.1:3000

## 8. Administrator Login

Default local development credentials:

- Username: admin
- Password: admin123

These credentials are intended for local demonstration only. Do not expose the development server publicly. Change the default administrator password and Django secret key and disable debug mode before any deployment.

New doctor and patient accounts require administrator approval.

## 9. Application Features

- User registration and login
- Administrator dashboard
- Doctor and patient dashboards
- Account approval and management
- Chest X-ray image upload
- Model prediction and confidence display
- Patient assignment
- Prediction history
- Downloadable PDF reports

## 10. Application Model

The web application uses the saved model located at:

model/pneumonia_cnn_model.h5

The application uses a separate saved model from the binary CNN evaluated in the training notebook.

Non-normal model outputs are grouped under Pneumonia for display purposes. This grouping does not represent a retrained binary classification model. The displayed confidence refers to the original model prediction.

The experimental results reported in Section 3 are from the training notebook and do not represent the performance of the separate application model.

The original binary CNN weights are not included in this submission.

The application model is stored using Git LFS. After cloning the repository, run git lfs pull to download the trained model.

## 11. Docker Setup

Docker configuration is included as an alternative setup option.

If required, copy backend/.env.example to backend/.env before starting Docker.

From the project root:

```bash
docker compose up --build
```

The application uses SQLite as its database.

## 12. Testing

The application was manually tested locally, including user registration, administrator approval, image upload, prediction, patient assignment and PDF report generation.

A fresh installation from the final submission ZIP and the Docker setup have not been independently verified.

## 13. Reproducing the Experiment

Download the dataset using the Kaggle link provided above.

Open train_model.ipynb and update the dataset and output paths according to your local environment before running the notebook.

The dataset is not included in the source submission.

## 14. Limitations

- The dataset has an imbalanced class distribution.
- The trained CNN has not been clinically validated.
- The web application uses a separate saved model.
- Further training and external dataset evaluation are needed.
- The application is intended for educational and research purposes only.

This application should not be used as a replacement for professional medical diagnosis.
