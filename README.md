# TechCart – E-Commerce Web Application

TechCart is a Django-based e-commerce web application that allows users to browse products, manage shopping carts, place orders, and share product reviews.

The project focuses on implementing core e-commerce functionality, database relationships, form validation, secure user authentication, and automated testing.

## Features

- User registration, login, logout, and profile management.
- Browse products by category.
- Search and filter products.
- Sort and paginate product listings.
- View product details and availability.
- Add products to the shopping cart.
- Increase and decrease cart quantities.
- Validate product stock before checkout.
- Place orders and view order history.
- View individual order details.
- Submit and update product reviews.
- Display average product ratings.
- Restrict users from accessing other users' orders.

## Technologies Used

### Backend
- Python
- Django 5.2.2

### Frontend
- HTML5
- CSS3
- Bootstrap
- JavaScript

### Database
- SQLite

### Tools
- Visual Studio Code
- Git
- GitHub

### Other
- Pillow for image handling
- python-dotenv for environment variable management
- Django Test Framework for automated testing

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/sudeshnachimmani/TechCart.git
cd TechCart
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows CMD:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root directory.

Add the following:

```env
SECRET_KEY=your-secret-key
DEBUG=True
```

Replace `your-secret-key` with a newly generated Django secret key. Never upload your actual `.env` file to GitHub.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Start the development server

```bash
python manage.py runserver
```

### 8. Open the application

Visit:

http://127.0.0.1:8000/

## Running Tests

Run the automated test suite using:

```bash
python manage.py test
```

The project currently includes 44 automated tests covering accounts, products, cart functionality, and orders.

## Future Improvements

- Deploy the application to a cloud hosting platform.
- Integrate an online payment gateway.
- Improve the user interface and shopping experience.
- Add additional e-commerce features.
