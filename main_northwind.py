import os
from dotenv import load_dotenv
import pyodbc

from CSVDataReceiver import CSVDataReceiver
from NorthWindDBManager import NorthWindDBManager

# Загружаем переменные окружения
load_dotenv()


def connect_to_db(driver, server, database, user, password):
    """Функция для подключения к базе данных"""
    connection_string = f"""DRIVER={{SQL Server}};
                            SERVER={server};
                            DATABASE={database};
                            UID={user};
                            PWD={password};"""
    try:
        connection = pyodbc.connect(connection_string)
        connection.autocommit = True
        return connection
    except pyodbc.Error as ex:
        print(f"Ошибка подключения к БД: {ex}")
        return None


def create_database_if_not_exists(connection_string, database_name):
    """Создание базы данных если она не существует"""
    try:
        # Подключаемся к master database для создания новой БД
        conn = pyodbc.connect(connection_string)
        conn.autocommit = True
        cursor = conn.cursor()

        # Проверяем существует ли база данных
        cursor.execute(f"SELECT database_id FROM sys.databases WHERE Name = '{database_name}'")
        exists = cursor.fetchone()

        if not exists:
            cursor.execute(f"CREATE DATABASE {database_name}")
            print(f"✅ База данных {database_name} создана")
        else:
            print(f"ℹ️ База данных {database_name} уже существует")

        conn.close()
        return True
    except pyodbc.Error as ex:
        print(f"❌ Ошибка при создании базы данных: {ex}")
        return False


def main():
    """Основная функция программы"""

    # Получаем параметры подключения из переменных окружения
    driver = os.getenv('MS_SQL_DRIVER')
    server = os.getenv('MS_SQL_SERVER')
    pad_database = os.getenv('MS_SQL_PAD_DATABASE', 'master')
    database_name = 'NorthWind'
    user = os.getenv('MS_SQL_USER')
    password = os.getenv('MS_SQL_KEY')

    # Проверяем наличие всех необходимых параметров
    if not all([driver, server, user, password]):
        print("❌ Ошибка: Не все параметры подключения указаны в .env файле")
        return

    connection = None

    try:
        # Строка подключения к серверу
        server_connection_string = f"""DRIVER={{SQL Server}};
                                        SERVER={server};
                                        UID={user};
                                        PWD={password};
                                        TrustServerCertificate=yes;"""

        # Создаем базу данных если её нет
        if not create_database_if_not_exists(server_connection_string, database_name):
            print("❌ Не удалось создать базу данных")
            return

        # Подключаемся к созданной базе данных
        connection = connect_to_db(driver, server, database_name, user, password)

        if not connection:
            print("❌ Не удалось подключиться к базе данных")
            return

        print(f"✅ Подключение к базе данных {database_name} установлено")

        # Загружаем данные из CSV файлов
        print("\n📁 Загрузка данных из CSV файлов...")

        customers_file = os.path.join('data', 'customers_data.csv')
        employees_file = os.path.join('data', 'employees_data.csv')
        orders_file = os.path.join('data', 'orders_data.csv')

        customers_data = CSVDataReceiver.get_customers_data(customers_file)
        employees_data = CSVDataReceiver.get_employees_data(employees_file)
        orders_data = CSVDataReceiver.get_orders_data(orders_file)

        print(f"✅ Загружено:")
        print(f"   - Клиентов: {len(customers_data)}")
        print(f"   - Сотрудников: {len(employees_data)}")
        print(f"   - Заказов: {len(orders_data)}")

        # Создаем менеджер базы данных
        db_manager = NorthWindDBManager(connection)

        # Удаляем существующие таблицы если они есть
        print("\n🗑️ Очистка существующих таблиц...")
        try:
            db_manager.cursor.execute("""
                IF OBJECT_ID('orders_data', 'U') IS NOT NULL DROP TABLE orders_data
            """)
            db_manager.cursor.execute("""
                IF OBJECT_ID('employees_data', 'U') IS NOT NULL DROP TABLE employees_data
            """)
            db_manager.cursor.execute("""
                IF OBJECT_ID('customers_data', 'U') IS NOT NULL DROP TABLE customers_data
            """)
            print("✅ Существующие таблицы удалены")
        except pyodbc.Error as ex:
            print(f"⚠️ Ошибка при удалении таблиц: {ex}")

        # Создаем таблицы
        print("\n📊 Создание таблиц...")
        db_manager.create_tables()
        print("✅ Таблицы успешно созданы")

        # Заполняем таблицы данными
        print("\n📝 Заполнение таблиц данными...")
        db_manager.insert_customers(customers_data)
        db_manager.insert_employees(employees_data)
        db_manager.insert_orders(orders_data)
        print("✅ Данные успешно загружены")

        # 1. SELECT с условием
        print("\n🔍 ОПЕРАЦИЯ 1: SELECT с условием")
        print("-" * 50)
        print("Сотрудники, родившиеся после 1960 года:")

        young_employees = db_manager.select_with_condition(
            'employees_data',
            "birth_date > '1960-01-01'"
        )

        for employee in young_employees[:5]:  # Показываем первых 5
            print(f"   • {employee['first_name']} {employee['last_name']} - {employee['birth_date']}")
        print(f"   Всего найдено: {len(young_employees)}")

        # 2. UPDATE операции
        print("\n✏️ ОПЕРАЦИЯ 2: UPDATE записи")
        print("-" * 50)

        # Проверяем текущую должность Nancy Davolio
        current = db_manager.select_with_condition(
            'employees_data',
            "first_name = ? AND last_name = ?",
            ['Nancy', 'Davolio']
        )

        if current:
            print(f"   Текущая должность Nancy Davolio: {current[0]['title']}")

            # Обновляем должность
            db_manager.update_record(
                'employees_data',
                {'title': 'Senior Sales Representative'},
                "first_name = ? AND last_name = ?",
                ['Nancy', 'Davolio']
            )
            print("   ✅ Должность обновлена на 'Senior Sales Representative'")

            # Проверяем обновление
            updated = db_manager.select_with_condition(
                'employees_data',
                "first_name = ? AND last_name = ?",
                ['Nancy', 'Davolio']
            )
            if updated:
                print(f"   Новая должность: {updated[0]['title']}")

        # 3. DELETE операции
        print("\n🗑️ ОПЕРАЦИЯ 3: DELETE записи")
        print("-" * 50)

        # Создаем тестовую запись
        test_employee_id = 999
        print("   Создание тестовой записи...")

        try:
            db_manager.cursor.execute("""
                INSERT INTO employees_data 
                (employee_id, first_name, last_name, title, birth_date, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (test_employee_id, 'Test', 'User', 'Tester', '1990-01-01', 'Test record for deletion'))
            print("   ✅ Тестовая запись создана")

            # Удаляем тестовую запись
            db_manager.delete_record(
                'employees_data',
                "employee_id = ?",
                [test_employee_id]
            )
            print("   ✅ Тестовая запись удалена")

            # Проверяем удаление
            check = db_manager.select_with_condition(
                'employees_data',
                "employee_id = ?",
                [test_employee_id]
            )
            if not check:
                print("   ✅ Проверка: запись действительно удалена")

        except pyodbc.Error as ex:
            print(f"   ❌ Ошибка при работе с тестовой записью: {ex}")

        # Показываем финальное состояние таблиц
        print("\n📋 ФИНАЛЬНОЕ СОСТОЯНИЕ ТАБЛИЦ")
        print("-" * 50)

        print("\nТаблица customers_data (первые 3 записи):")
        customers_sample = db_manager.select_with_condition('customers_data')
        for customer in customers_sample[:3]:
            print(f"   • {customer['customer_id']}: {customer['company_name']}")

        print("\nТаблица employees_data (первые 3 записи):")
        employees_sample = db_manager.select_with_condition('employees_data')
        for employee in employees_sample[:3]:
            print(f"   • {employee['first_name']} {employee['last_name']} - {employee['title']}")

        print("\nТаблица orders_data (первые 3 записи):")
        orders_sample = db_manager.select_with_condition('orders_data')
        for order in orders_sample[:3]:
            print(f"   • Заказ #{order['order_id']}: {order['ship_city']} - {order['order_date']}")

        print("\n" + "=" * 50)
        print("✅ ВСЕ ОПЕРАЦИИ УСПЕШНО ВЫПОЛНЕНЫ!")
        print("=" * 50)

    except pyodbc.Error as ex:
        print(f"❌ Ошибка базы данных: {ex}")
    except FileNotFoundError as ex:
        print(f"❌ Файл не найден: {ex}")
    except Exception as ex:
        print(f"❌ Непредвиденная ошибка: {ex}")
    finally:
        if connection:
            connection.close()
            print("\n🔌 Соединение с базой данных закрыто")


if __name__ == '__main__':
    main()