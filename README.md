# Advanced E-Commerce Analytics Platform

## 🚀 Project Overview

A comprehensive e-commerce analytics platform designed to track, analyze, and predict business performance using advanced data analytics and machine learning techniques.

### 🎯 Objectives
- **Sales Analytics**: Real-time sales tracking and trend analysis
- **User Behavior**: Customer segmentation and purchasing pattern analysis
- **Product Performance**: Category and individual product analytics
- **Predictive Analytics**: ML-powered sales forecasting
- **Automated Reporting**: PDF/CSV report generation

### 🛠️ Tech Stack
- **Frontend**: HTML5, CSS3, JavaScript, Tailwind CSS, ApexCharts, Leaflet
- **Backend**: PHP 8.x, RESTful APIs
- **Database**: MySQL 8.0
- **ML Integration**: Python 3.9+, Jupyter Notebooks
- **Data Visualization**: ApexCharts, Leaflet
- **Data Source**: Superstore Dataset

## 👥 Team Roles

- **A** - UI/UX & Frontend Development
- **B** - Backend API Development
- **C** - Database Schema & Queries
- **D** - Data Visualization & Charts
- **E** - Machine Learning Integration

## 📁 Project Structure

```
Internship_project/
├── 📊 data/                    # Dataset files
├── 🎨 frontend/               # UI/UX & Frontend (Role A)
├── 🔧 backend/                # PHP API Development (Role B)
├── 🗄️ database/              # Database Schema & Queries (Role C)
├── 🤖 ml/                     # Machine Learning (Role E)
├── 📈 assets/                 # Static assets
├── 📚 docs/                   # Documentation
├── 🛠️ utils/                  # Helper scripts
├── ⚙️ config/                 # Configuration files
└── 🧪 tests/                  # Testing suite
```

## 🚀 Local Deployment (Without Git)

If you received this project as a zip file, follow these steps to set it up and run it on your local machine:

### 1. Prerequisites

- **XAMPP** (or WAMP/LAMP/MAMP) for PHP and MySQL
- **Python 3.9+** (if you plan to use the ML features)
- **A modern web browser** (e.g., Chrome, Firefox)

### 2. Extract the Project

1. Unzip the `Internship_project.zip` file.
2. Move the extracted `Internship_project` folder into your XAMPP `htdocs` directory (usually `C:\xampp\htdocs\` on Windows).

### 3. Database Setup

1. **Start XAMPP** and ensure both **Apache** and **MySQL** are running.
2. Open [http://localhost/phpmyadmin](http://localhost/phpmyadmin) in your browser.
3. Click the **Databases** tab, enter a database name (e.g., `superstore`), and click **Create**.
4. With the new database selected, go to the **Import** tab.
5. Click **Choose File** and select `database/schemas/database_schema.sql` from the project folder, then click **Go**.
6. *(Optional)* To import sample data, repeat the import process with `database/migrations/data_migration_script.sql`.

### 4. Configure Database Connection

1. Go to `config/` in the project folder.
2. Copy `database.example.php` and rename the copy to `database.php`.
3. Open `database.php` in a text editor and update the following values to match your local MySQL setup:
   ```php
   $db_host = 'localhost';
   $db_name = 'superstore'; // or the name you chose
   $db_user = 'root';       // default XAMPP user
   $db_pass = '';           // default XAMPP password is empty. I have connected to my database so it shows Mahesh_123$ as the password so, please update it.
   ```
4. Save the file.

### 5. Access the Project

- Open your browser and go to:  
  [http://localhost/Internship_project/](http://localhost/Internship_project/)

### 6. (Optional) Set Up Python/ML Environment

If you want to use the machine learning features:

1. Open a terminal/command prompt.
2. Navigate to the `ml/` directory:
   ```sh
   cd C:\xampp\htdocs\Internship_project\ml
   ```
3. *(Optional)* Create a virtual environment:
   ```sh
   python -m venv venv
   venv\Scripts\activate  # On Windows
   ```
4. Install dependencies:
   ```sh
   pip install -r requirements.txt
   ```

## 📊 Key Features

### Analytics Dashboard
- Real-time sales metrics
- Interactive charts and graphs
- Customer segmentation analysis
- Product performance tracking

### API Endpoints
- `/api/sales` - Sales data endpoints
- `/api/customers` - Customer analytics
- `/api/products` - Product performance
- `/api/predictions` - ML predictions

### Machine Learning
- Sales forecasting models
- Customer behavior prediction
- Product recommendation engine
- Anomaly detection

## 🔧 Development Workflow

### For Frontend Developers (Role A)
```bash
cd frontend/
# Work on HTML, CSS, JS files
# Use Tailwind CSS for responsive design
# Use ApexCharts for charts and Leaflet for maps
```

### For Backend Developers (Role B)
```bash
cd backend/
# Develop PHP APIs
# Test with Postman or similar
```

### For Database Developers (Role C)
```bash
cd database/
# Modify schemas in schemas/
# Create queries in queries/
# Run migrations in migrations/
```

### For Data Visualization (Role D)
```bash
cd frontend/js/
# Create charts and visualizations
# Integrate with ApexCharts/Leaflet
```

### For ML Engineers (Role E)
```bash
cd ml/
# Work on Jupyter notebooks
# Develop prediction models
# Test with sample data
```

## 📈 Sample Analytics Queries

The platform includes pre-built queries for:
- Monthly sales analysis
- Top-performing products
- Customer segment analysis
- Regional performance
- Profit margin calculations

## 🧪 Testing

```bash
# Run unit tests
cd tests/unit
php test_runner.php

# Run integration tests
cd tests/integration
php api_tests.php
```

## 📚 Documentation

- **API Documentation**: `docs/api/`
- **Database Schema**: `docs/database/`
- **Deployment Guide**: `docs/deployment/`
- **ER Diagram**: `docs/database/ER_Diagram.md`

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For questions or issues:
1. Check the documentation in `docs/`
2. Review the database schema in `database/schemas/`
3. Test with sample data in `data/`

---

**Built with ❤️ by the Advanced E-Commerce Analytics Team** 