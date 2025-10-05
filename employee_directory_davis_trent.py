# COSC 2436 Python Programming Assignment – Review Chapters 9, 12, 13, 14
# Program: Employee Directory Program
# Author: Trent Davis
# Date: 2025-10-05
#
# trent's notes:
# - intentionally plain: easy to read > fancy tricks
# - spec says use getters/setters; rolling with that
#   so no @property this time
# - sort by ID so output order stays stable
# - if stuff breaks, read_file() is the usual suspect
#
# input file shape (one per line, spaces between fields):
#   <ID:int> <name:str> <department:str> <pay:float>
#
# note: write_to_file() replaces employees.txt

# ----------------------- Employee Class  -----------------------
class Employee:
    """simple data holder; explicit getters/setters because that's the requirement."""
    def __init__(self, ID=-999, name='', department='', pay=0.0):
        self.set_ID(ID)
        self.set_name(name)
        self.set_department(department)
        self.set_pay(pay)

    # Getters
    def get_ID(self):
        return self.__id

    def get_name(self):
        return self.__name

    def get_department(self):
        return self.__dept

    def get_pay(self):
        return self.__pay

    # Setters
    def set_ID(self, ID):
        if not isinstance(ID, int):
            raise TypeError('ID must be int.')
        self.__id = ID

    def set_name(self, name):
        if not isinstance(name, str):
            raise TypeError('name must be str.')
        self.__name = name

    def set_department(self, department):
        if not isinstance(department, str):
            raise TypeError('department must be str.')
        self.__dept = department

    def set_pay(self, pay):
        try:
            value = float(pay)
        except (TypeError, ValueError):
            raise TypeError('pay must be float-like.')
        self.__pay = value

    def __str__(self):
        return f"Employee(ID={self.__id}, name='{self.__name}', department='{self.__dept}', pay={self.__pay:.2f})"

    @classmethod
    def from_line(cls, line: str):
        """Parse a single space-delimited employee line."""
        parts = line.split()
        if len(parts) != 4:
            raise ValueError('bad row')
        id_str, name, dept, pay_str = parts
        return cls(int(id_str), name, dept, float(pay_str))


# -------------------- EmployeeDirectory Class --------------------
class EmployeeDirectory:
    def __init__(self):
        # list keeps order; dict is the 'report' view
        self.employee_list = []
        self.employee_dict = {}

    def _find_index(self, emp_id: int) -> int:
        """Return index of employee with matching ID, or -1 if not found."""
        for i, e in enumerate(self.employee_list):
            if e.get_ID() == emp_id:
                return i
        return -1

    # CRUD on list
    def add_employee(self, emp_obj):
        # skip if that ID already exists
        if self._find_index(emp_obj.get_ID()) != -1:
            return  # silently ignore duplicates to keep file stable
        self.employee_list.append(emp_obj)

    def del_employee(self, emp_obj):
        # remove by id; if missing, say so
        target_id = emp_obj.get_ID()
        idx = self._find_index(target_id)
        if idx == -1:
            print(f"ID:{target_id} not found; deletion aborted.")
        else:
            self.employee_list.pop(idx)

    # File I/O
    def read_file(self, file_name):
        # expect 4 space-separated fields; tweak here if the format changes
        result = []
        with open(file_name, 'r', encoding='utf-8') as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith('#'):
                    continue
                try:
                    result.append(Employee.from_line(line))
                except Exception:
                    # bad line? skip it.
                    continue
        return result

    def update_employee_dir(self, file_name):
        # refresh list from disk
        self.employee_list = self.read_file(file_name)

    def write_to_file(self, file_name):
        # write a sorted snapshot for stable diffs
        with open(file_name, 'w', encoding='utf-8') as f:
            for e in sorted(self.employee_list, key=lambda x: x.get_ID()):
                f.write(f"{e.get_ID()} {e.get_name()} {e.get_department()} {e.get_pay():.1f}\n")  # keep 1 decimal

    # Dict view
    def write_to_dict(self):
        # build dict-of-lists view from sorted rows
        rows = sorted(self.employee_list, key=lambda e: e.get_ID())
        self.employee_dict = {
            'ID': [e.get_ID() for e in rows],
            'name': [e.get_name() for e in rows],
            'department': [e.get_department() for e in rows],
            'pay': [float(e.get_pay()) for e in rows],
        }

    def display_dict(self):
        # print in the sample format
        if not self.employee_dict:
            print('<empty directory>')
            return
        print(f"ID        : {self.employee_dict['ID']}")
        print(f"name      : {self.employee_dict['name']}")
        print(f"department: {self.employee_dict['department']}")
        print(f"pay       : {self.employee_dict['pay']}")


# ------------------------------- Demo / Main -------------------------------
def main():
    # set EMP_FILE via env var if needed
    import os
    EMP_FILE = os.environ.get('EMP_FILE_PATH', 'employees.txt')

    directory = EmployeeDirectory()

    try:
        # load whatever's already there
        directory.update_employee_dir(EMP_FILE)

        # add three sample rows per spec
        emp1 = Employee(106, 'Emp1', 'Accounting', 56000.0)
        emp2 = Employee(107, 'Emp2', 'Sales', 80000.0)
        emp3 = Employee(108, 'Emp3', 'Marketing', 90000.0)

        directory.add_employee(emp1)
        directory.add_employee(emp2)
        directory.add_employee(emp3)

        # uncomment to test the 'not found' delete path
        # directory.del_employee(Employee(999, '', '', 0.0))

    except FileNotFoundError:
        print(f'File not found: {EMP_FILE}')
    except Exception as ex:
        print(ex)
    finally:
        # write, rebuild dict, and display
        try:
            directory.write_to_file(EMP_FILE)
            directory.write_to_dict()
            directory.display_dict()
        except Exception as ex2:
            print(ex2)

if __name__ == '__main__':
    main()
