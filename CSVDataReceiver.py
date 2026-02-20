import csv


class CSVDataReceiver:
    """Класс для получения данных из CSV файлов"""

    @staticmethod
    def read_csv_file(filename):
        """Чтение CSV файла и преобразование в список словарей"""
        data = []
        try:
            with open(filename, 'r', encoding='utf-8-sig') as fp:
                reader = csv.DictReader(fp)
                for row in reader:
                    # Очищаем данные от возможных кавычек
                    cleaned_row = {}
                    for key, value in row.items():
                        if value:
                            cleaned_row[key.strip('"')] = value.strip('"')
                        else:
                            cleaned_row[key.strip('"')] = value
                    data.append(cleaned_row)
        except FileNotFoundError:
            print(f"Файл {filename} не найден")
            return []
        except Exception as ex:
            print(f"Ошибка при чтении файла {filename}: {ex}")
            return []
        return data

    @staticmethod
    def get_customers_data(filename):
        """Получение данных о клиентах"""
        customers = CSVDataReceiver.read_csv_file(filename)
        # Преобразуем имена полей для соответствия таблице
        formatted_customers = []
        for customer in customers:
            formatted_customers.append({
                'customer_id': customer.get('customer_id', ''),
                'company_name': customer.get('company_name', ''),
                'contact_name': customer.get('contact_name', '')
            })
        return formatted_customers

    @staticmethod
    def get_employees_data(filename):
        """Получение данных о сотрудниках с добавлением ID"""
        employees = CSVDataReceiver.read_csv_file(filename)
        formatted_employees = []

        # Добавляем ID каждому сотруднику (начиная с 1)
        for idx, employee in enumerate(employees, start=1):
            formatted_employees.append({
                'employee_id': idx,
                'first_name': employee.get('first_name', ''),
                'last_name': employee.get('last_name', ''),
                'title': employee.get('title', ''),
                'birth_date': employee.get('birth_date', ''),
                'notes': employee.get('notes', '')
            })
        return formatted_employees

    @staticmethod
    def get_orders_data(filename):
        """Получение данных о заказах"""
        orders = CSVDataReceiver.read_csv_file(filename)
        formatted_orders = []
        for order in orders:
            # Проверяем, что order_id существует и является числом
            try:
                order_id = int(order.get('order_id', 0)) if order.get('order_id') else 0
            except ValueError:
                order_id = 0

            try:
                employee_id = int(order.get('employee_id', 0)) if order.get('employee_id') else 0
            except ValueError:
                employee_id = 0

            formatted_orders.append({
                'order_id': order_id,
                'customer_id': order.get('customer_id', ''),
                'employee_id': employee_id,
                'order_date': order.get('order_date', ''),
                'ship_city': order.get('ship_city', '')
            })
        return formatted_orders


# Добавим небольшую тестовую функцию для проверки
def test_csv_reader():
    """Тестовая функция для проверки чтения CSV файлов"""
    print("Тестирование CSVDataReceiver:")
    print("-" * 40)

    # Проверяем чтение файлов (если они существуют)
    test_files = [
        ('data/customers_data.csv', 'get_customers_data'),
        ('data/employees_data.csv', 'get_employees_data'),
        ('data/orders_data.csv', 'get_orders_data')
    ]

    for filename, method_name in test_files:
        try:
            method = getattr(CSVDataReceiver, method_name)
            data = method(filename)
            print(f"{method_name}: загружено {len(data)} записей")
            if data:
                print(f"  Пример: {data[0]}")
        except FileNotFoundError:
            print(f"  Файл {filename} не найден")
        except Exception as ex:
            print(f"  Ошибка: {ex}")


if __name__ == '__main__':
    test_csv_reader()