import pyodbc


class NorthWindDBManager:
    """Класс для управления базой данных NorthWind"""

    def __init__(self, conn_obj):
        """
        Инициализация менеджера базы данных

        Args:
            conn_obj: объект подключения к базе данных (pyodbc.Connection)
        """
        self.conn = conn_obj
        self.cursor = self.conn.cursor()

    def create_tables(self):
        """Создание всех таблиц в базе данных"""
        try:
            # Создание таблицы customers_data
            customers_table_query = """
            CREATE TABLE customers_data (
                customer_id NVARCHAR(10) PRIMARY KEY,
                company_name NVARCHAR(100) NOT NULL,
                contact_name NVARCHAR(50) NOT NULL
            )
            """

            # Создание таблицы employees_data
            employees_table_query = """
            CREATE TABLE employees_data (
                employee_id INT PRIMARY KEY,
                first_name NVARCHAR(100) NOT NULL,
                last_name NVARCHAR(100) NOT NULL,
                title NVARCHAR(100) NOT NULL,
                birth_date DATE NOT NULL,
                notes NVARCHAR(1000) NOT NULL
            )
            """

            # Создание таблицы orders_data
            orders_table_query = """
            CREATE TABLE orders_data (
                order_id INT PRIMARY KEY,
                customer_id NVARCHAR(10) NOT NULL,
                employee_id INT NOT NULL,
                order_date DATE NOT NULL,
                ship_city NVARCHAR(100) NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers_data(customer_id),
                FOREIGN KEY (employee_id) REFERENCES employees_data(employee_id)
            )
            """

            print("Создание таблицы customers_data...")
            self.cursor.execute(customers_table_query)

            print("Создание таблицы employees_data...")
            self.cursor.execute(employees_table_query)

            print("Создание таблицы orders_data...")
            self.cursor.execute(orders_table_query)

            return True

        except pyodbc.Error as ex:
            print(f"Ошибка при создании таблиц: {ex}")
            return False

    def insert_customers(self, customers_data):
        """
        Вставка данных о клиентах

        Args:
            customers_data: список словарей с данными клиентов
        """
        query = """
        INSERT INTO customers_data (customer_id, company_name, contact_name)
        VALUES (?, ?, ?)
        """

        success_count = 0
        for customer in customers_data:
            try:
                self.cursor.execute(query,
                                    customer['customer_id'],
                                    customer['company_name'],
                                    customer['contact_name'])
                success_count += 1
            except pyodbc.Error as ex:
                print(f"Ошибка при вставке клиента {customer.get('customer_id', 'Unknown')}: {ex}")

        print(f"Вставлено {success_count} из {len(customers_data)} записей о клиентах")
        return success_count

    def insert_employees(self, employees_data):
        """
        Вставка данных о сотрудниках

        Args:
            employees_data: список словарей с данными сотрудников
        """
        query = """
        INSERT INTO employees_data (employee_id, first_name, last_name, title, birth_date, notes)
        VALUES (?, ?, ?, ?, ?, ?)
        """

        success_count = 0
        for employee in employees_data:
            try:
                self.cursor.execute(query,
                                    employee['employee_id'],
                                    employee['first_name'],
                                    employee['last_name'],
                                    employee['title'],
                                    employee['birth_date'],
                                    employee['notes'])
                success_count += 1
            except pyodbc.Error as ex:
                print(f"Ошибка при вставке сотрудника {employee.get('employee_id', 'Unknown')}: {ex}")

        print(f"Вставлено {success_count} из {len(employees_data)} записей о сотрудниках")
        return success_count

    def insert_orders(self, orders_data):
        """
        Вставка данных о заказах

        Args:
            orders_data: список словарей с данными заказов
        """
        query = """
        INSERT INTO orders_data (order_id, customer_id, employee_id, order_date, ship_city)
        VALUES (?, ?, ?, ?, ?)
        """

        success_count = 0
        for order in orders_data:
            try:
                self.cursor.execute(query,
                                    order['order_id'],
                                    order['customer_id'],
                                    order['employee_id'],
                                    order['order_date'],
                                    order['ship_city'])
                success_count += 1
            except pyodbc.Error as ex:
                print(f"Ошибка при вставке заказа {order.get('order_id', 'Unknown')}: {ex}")

        print(f"Вставлено {success_count} из {len(orders_data)} записей о заказах")
        return success_count

    def select_with_condition(self, table_name, condition=None, params=None):
        """
        Получение данных из таблицы с заданным условием

        Args:
            table_name: имя таблицы
            condition: условие WHERE (например, "birth_date > ?")
            params: параметры для условия (список или кортеж)

        Returns:
            список словарей с данными
        """
        try:
            query = f"SELECT * FROM {table_name}"
            if condition:
                query += f" WHERE {condition}"

            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)

            # Получаем названия колонок
            columns = [column[0] for column in self.cursor.description]
            results = []

            for row in self.cursor.fetchall():
                results.append(dict(zip(columns, row)))

            return results

        except pyodbc.Error as ex:
            print(f"Ошибка при выполнении запроса: {ex}")
            return []

    def update_record(self, table_name, set_values, condition, params):
        """
        Изменение записи в таблице

        Args:
            table_name: имя таблицы
            set_values: словарь {колонка: значение} для обновления
            condition: условие WHERE (например, "employee_id = ?")
            params: параметры для условия (список)

        Returns:
            bool: успешность операции
        """
        try:
            set_clause = ", ".join([f"{col} = ?" for col in set_values.keys()])
            query = f"UPDATE {table_name} SET {set_clause} WHERE {condition}"

            all_params = list(set_values.values()) + params
            self.cursor.execute(query, all_params)
            print(f"Запись в таблице {table_name} успешно обновлена")
            return True

        except pyodbc.Error as ex:
            print(f"Ошибка при обновлении записи: {ex}")
            return False

    def delete_record(self, table_name, condition, params):
        """
        Удаление записи из таблицы

        Args:
            table_name: имя таблицы
            condition: условие WHERE (например, "employee_id = ?")
            params: параметры для условия (список)

        Returns:
            bool: успешность операции
        """
        try:
            query = f"DELETE FROM {table_name} WHERE {condition}"
            self.cursor.execute(query, params)
            print(f"Запись из таблицы {table_name} успешно удалена")
            return True

        except pyodbc.Error as ex:
            print(f"Ошибка при удалении записи: {ex}")
            return False

    def display_table_data(self, table_name, limit=10):
        """
        Отображение данных из таблицы

        Args:
            table_name: имя таблицы
            limit: максимальное количество записей для отображения
        """
        try:
            query = f"SELECT TOP {limit} * FROM {table_name}"
            self.cursor.execute(query)

            columns = [column[0] for column in self.cursor.description]
            print(f"\nДанные из таблицы {table_name}:")
            print("-" * 80)

            # Вывод заголовков
            header = " | ".join(columns)
            print(header)
            print("-" * 80)

            # Вывод данных
            rows = self.cursor.fetchall()
            for row in rows:
                row_str = " | ".join(str(val)[:20] for val in row)
                print(row_str)
            print("-" * 80)
            print(f"Всего показано записей: {len(rows)}")

        except pyodbc.Error as ex:
            print(f"Ошибка при чтении данных: {ex}")

    def table_exists(self, table_name):
        """
        Проверка существования таблицы

        Args:
            table_name: имя таблицы

        Returns:
            bool: существует ли таблица
        """
        try:
            query = """
            SELECT COUNT(*) 
            FROM information_schema.tables 
            WHERE table_name = ?
            """
            self.cursor.execute(query, (table_name,))
            count = self.cursor.fetchone()[0]
            return count > 0
        except pyodbc.Error:
            return False

    def get_table_count(self, table_name):
        """
        Получение количества записей в таблице

        Args:
            table_name: имя таблицы

        Returns:
            int: количество записей
        """
        try:
            query = f"SELECT COUNT(*) FROM {table_name}"
            self.cursor.execute(query)
            return self.cursor.fetchone()[0]
        except pyodbc.Error as ex:
            print(f"Ошибка при получении количества записей: {ex}")
            return 0


# Добавим небольшую тестовую функцию для проверки
def test_db_manager():
    """Тестовая функция для проверки класса NorthWindDBManager"""
    print("Тестирование NorthWindDBManager:")
    print("-" * 40)
    print("Класс успешно загружен")
    print("Доступные методы:")
    methods = [method for method in dir(NorthWindDBManager) if not method.startswith('_')]
    for method in methods:
        print(f"  - {method}")


if __name__ == '__main__':
    test_db_manager()