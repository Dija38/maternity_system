# maternity_system
Got it! Here’s a **detailed README.md** for your **Maternity Management System**, including setup instructions for cloning, activating the virtual environment, installing dependencies, and accessing user roles.  

---

### **README.md** for Your Django Project  

```markdown
# Maternity Management System  

A Django-based system for managing maternity records, designed to handle roles for **Admin, Midwife, Clerk, and Patient**.  

## **Features**  
- Role-based authentication  
- Patient record management  
- Maternity checkup and history tracking  
- Secure access for authorized users  

---

## **1. Doenload or Clone the Repository**  
To get started, Download the code or clone this repository:  

if u choose to clone use this repo link
```bash
git clone https://github.com/Al3x-Alison/maternity_system.git
cd maternity_system
```

---

## **2. Set Up the Virtual Environment**  
This project already includes a virtual environment (`maternity_env`). Activate it before running any commands.

### **Windows**  
```bash
maternity_env\Scripts\activate
```

### **Mac/Linux**  
```bash
source maternity_env/bin/activate
```

---

## **3. Install Dependencies**  
Once the virtual environment is activated, install the required dependencies:  

```bash
pip install -r requirements.txt
```

---

## **4. Apply Database Migrations**  
```bash
python manage.py makemigrations
python manage.py migrate
```

---

## **5. Run the Development Server**  
```bash
python manage.py runserver
```
The application will be available at **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)**.  

---

## **6. Default User Roles & Credentials**  

| Role      | Username | Password | Permissions |
|-----------|---------|----------|-------------|
| **Admin** | admin   | test@1234 | manage  hospital employee |
| **Midwife** | midwife | test@1234 | Manage Maternity Records, create and manage pregnancy for patient, create appointment, manage delivery |
| **Clerk**  | clerk   | test@1234 | Manage Patient Records, manage patient in the system (add, update and delete) |
| **Patient** | patient1 | test@1234 | View Personal Records, create appointment |
| **Patient** | patient2 | test@1234 | View Personal Records, create appointment |

*(Change these credentials after the first login.)*

---

## **7. Create a Superuser (If Needed)**  
If you need to create an admin account manually, run:  

```bash
python manage.py createsuperuser
```

Follow the prompts to set up an admin user.

---

## **8. Environment Variables**  
If the project uses environment variables, create a `.env` file in the project root and define:  

```env
SECRET_KEY=your_secret_key_here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

---

## **9. Contributing**  
- Fork the repository  
- Create a feature branch (`git checkout -b feature-name`)  
- Commit changes (`git commit -m "Add new feature"`)  
- Push to your branch (`git push origin feature-name`)  
- Open a pull request  

---

## **10. License**  
This project is licensed under the Fuse Tech SL Ltd License.  

---

## **11. Contact**  
For any issues or contributions, open an issue on GitHub or contact the project maintainer alexofficial176@gmail.com.  
```

---

This README will ensure that anyone using the project has **clear instructions** for setup and usage. 🚀
