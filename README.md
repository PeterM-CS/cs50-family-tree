# Family Tree Explorer



## Description



Family Tree Explorer is a web application that transforms historical genealogical records into an interactive and searchable family tree. The project allows users to browse individuals, explore family relationships across generations, view basic statistics, and access original family tree documents.



The data used in this project originated from professionally compiled genealogical records. These records were originally provided as Word documents and PDF family tree charts. The data was parsed, structured, and stored in a relational database to make it searchable and easy to navigate through a web interface.



This project was created as the final project for CS50.



---



## Features



- Browse and search family members by name

- Individual profile pages with family relationships

- Parent–child navigation across generations

- Statistical summaries of genealogical data

- Access to original family tree PDFs for both parental sides

- Clean and responsive interface using HTML and CSS



---


## Data and Design



The original genealogical data used in this project was provided in Word documents containing structured but unnormalized historical records. While the information followed a consistent human-readable format, it was not immediately suitable for computational analysis or querying.



To transform this data into a usable form, the following pipeline was designed:



1. The Word documents were parsed programmatically and converted into intermediate CSV files. This step involved extracting names, dates, and relationship information while preserving references to the original document structure.



2. The CSV data was then imported into a SQLite database using a custom import script. During this process, records were normalized to avoid duplication and to enforce consistency across individuals and events.



3. A relational database schema was designed to model genealogical relationships accurately. Separate tables were created for:

- People, representing individual family members

- Events, representing life events such as births and deaths

- Relationships, representing parent–child connections between individuals



This separation allows complex relationships to be expressed using foreign keys and enables efficient querying across generations.



SQLite was chosen as the database engine because it is lightweight, portable, and well-suited for a local, read-only application. It requires no external server and integrates naturally with Python.



Flask was used as the web framework to connect the database to dynamic HTML templates. Routes were designed to retrieve and display relational data, allowing users to navigate family relationships, perform searches, and view aggregate statistics.


## Technologies Used



- Python

- Flask

- SQLite

- HTML / CSS

- Git and GitHub

## How to use the application

1. create and activate a virtual enviorment:
   python3 -m venv .venv
   source .venv/bin/activate
   on Windows: .\.venv\Scripts\Activate.ps1

2. install dependencies:
   pip install flask python-docx

3. initialize the database:
   start the server: python app.py
   open in browser and visit: http://127.0.0.1:5000/init

4. Import the genealigical data:
   python import_data.py

5. Run the application:
   python app.py

6. Open the application in the browser:
   http://127.0.0.1:5000

After these steps the application is fully enabled and ready to use.


## Video URL: https://youtu.be/eeXsBjr-_IY





      