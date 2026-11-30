file_content = ("This file was created automatically using Python file handling. " * 4)[:200]

with open("list.txt", "w") as file:
    file.write(file_content)

print("Created list.txt and wrote 200 characters.")



# w.a p to crete a employee a employees.csv files autometicly and write a all detail of employee datat like id,name,age,mobile salary by file handling
# w.a.p to change the file name aur rename the file name list .txt to lisst examples .txt via faile handling 



import csv
from pathlib import Path


file_content = ("This file was created automatically using Python file handling. " * 4)[:200]
list_file = Path("list.txt")
renamed_file = Path("lisst examples.txt")

with list_file.open("w", encoding="utf-8") as file:
    file.write(file_content)

with open("employees.csv", "w", newline="",) as file:
    writer = csv.writer(file)
    writer.writerow(["id", "name", "age", "mobile", "salary"])
    writer.writerow([1, "Example Employee", 30, "0000000000", 50000])

list_file.replace(renamed_file)

print("Created employees.csv with an example employee.")
print(f"Created {renamed_file} by renaming list.txt.")
