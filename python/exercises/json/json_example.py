# # JSON STRINGS
# {"name": "Patricia"}
# { "city":"Delhi\/India" }

# # JSON Number
# { "age": 20 }
# { "percentage": 82.44}

# # JSON Boolean
# { "result" : true }

# # JSON Null
# {
#   "result" : true,
#   "grade" : null,
#   "rollno" : 210
# }

# # JSON Object
# {
# "Geek":{ "name":"Peter", "age":20, "score": 50.05}
# }

# # JSON Array

# {
# "geek":[ "Sahil", "Vivek", "Rahul" ]
# }

# {
#   "collection" : [
#         {"id" : 101},
#         {"id" : 102},
#         {"id" : 103}
#   ]
# }

# json.dump()   Python -> JSON file

# json.load()   JSON file -> Python

# json.dumps()  Python -> JSON string

# json.loads()  JSON string -> Python


import json

json_a={"name": "John","age": 31,"Salary": 30000}
json_b = json.dumps(json_a)
print(json_b)
print()


from pathlib import Path

name = input("Enter name: ")
age = int(input("Enter age: "))

new_dict = {"name": name, "age": age}
print(new_dict)

# A relative path saves the file in the program's working directory, which
# may not be the folder containing this script. Save it beside this script.
output_file = Path(__file__).with_name("student.json")
with output_file.open("w", encoding="utf-8") as file:
    json.dump(new_dict, file, indent=4)

print(f"Saved JSON to: {output_file}")



