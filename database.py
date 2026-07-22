import sqlite3

conn = sqlite3.connect("internships.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS internships(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    company TEXT,
    domain TEXT,
    skills TEXT,
    description TEXT,
    link TEXT,
    rating REAL
)
""")

sample_data = [
("Python Developer Intern","Infosys","Software","Python, Flask, SQL","Develop backend applications","https://careers.infosys.com",4.8),
("AI/ML Intern","Google","Artificial Intelligence","Python, Machine Learning","Work on AI models","https://careers.google.com",4.9),
("Data Analyst Intern","Microsoft","Data Science","Python, Excel, SQL","Analyze business data","https://careers.microsoft.com",4.7),
("Web Development Intern","TCS","Web Development","HTML, CSS, JavaScript","Build responsive websites","https://www.tcs.com/careers",4.5),
("Cyber Security Intern","IBM","Cyber Security","Networking, Linux","Security testing","https://www.ibm.com/careers",4.8),
("Cloud Computing Intern","Amazon AWS","Cloud","AWS, Linux","Cloud deployment","https://www.amazon.jobs",4.9),
("Electronics Intern","Intel","Electronics","Embedded C, Arduino","Embedded systems","https://jobs.intel.com",4.6),
("IoT Intern","Bosch","IoT","Arduino, Sensors","IoT projects","https://www.bosch.com/careers",4.7),
("VLSI Intern","Qualcomm","VLSI","Verilog, FPGA","Chip Design","https://www.qualcomm.com/company/careers",4.8),
("PM Internship Scheme","Government of India","All Domains","Communication, Technical Skills","PM Internship Scheme","https://pminternship.mca.gov.in",5.0)
]

cursor.execute("SELECT COUNT(*) FROM internships")

if cursor.fetchone()[0] == 0:
    cursor.executemany(
        "INSERT INTO internships(title,company,domain,skills,description,link,rating) VALUES(?,?,?,?,?,?,?)",
        sample_data
    )

conn.commit()
conn.close()

print("Database Created Successfully")