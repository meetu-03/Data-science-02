# how to create json file in python
# JSON stands for JavaScript Object Notation
# JSON stores application data in a structured way

import json

data = {
    "name": "John",
    "age": 30,
    "city": "New York"
}

with open("data.json", "w") as f:
    json.dump(data, f, indent=4)

print("JSON data created successfully")