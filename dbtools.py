import inspect


def orm(cursor, dto_type):
    # the following line retrieve the argument names of the constructor
    args = inspect.getfullargspec(dto_type.__init__).args

    # the first argument of the constructor will be 'self', it does not correspond
    # to any database field, so we can ignore it.
    args = args[1:]

    # gets the names of the columns returned in the cursor
    col_names = [column[0] for column in cursor.description]

    # map them into the position of the corresponding constructor argument
    col_mapping = [col_names.index(arg) for arg in args]
    return [row_map(row, col_mapping, dto_type) for row in cursor.fetchall()]


def row_map(row, col_mapping, dto_type):
    ctor_args = [row[idx] for idx in col_mapping]
    return dto_type(*ctor_args)


class Dao(object):
    def __init__(self, dto_type, conn):
        self._conn = conn
        self._dto_type = dto_type

        # dto_type is a class, its __name__ field contains a string representing the name of the class.
        self._table_name = dto_type.__name__.lower() + 's'

    def insert(self, dto_instance):
        ins_dict = vars(dto_instance)

        column_names = ','.join(ins_dict.keys())
        params = list(ins_dict.values())
        qmarks = ','.join(['?'] * len(ins_dict))

        stmt = 'INSERT INTO {} ({}) VALUES ({})' \
            .format(self._table_name, column_names, qmarks)

        self._conn.execute(stmt, params)

    def find_all(self):
        c = self._conn.cursor()
        c.execute('SELECT * FROM {}'.format(self._table_name))
        return orm(c, self._dto_type)
    
    def find(self, **keyvals):
        column_names = keyvals.keys()
        params = list(keyvals.values())
 
        stmt = 'SELECT * FROM {} WHERE {}' \
               .format(self._table_name, ' AND '.join([col + '=?' for col in column_names]))
 
        c = self._conn.cursor()
        c.execute(stmt, params)
        return orm(c, self._dto_type)
    
    def findOrdered(self, table_name, order_by):
        stmt = f'SELECT * FROM {table_name} ORDER BY {order_by}'

        c = self._conn.cursor()
        c.execute(stmt)
        return orm(c, self._dto_type)

    def delete(self, **keyvals):
        column_names = keyvals.keys()
        params = list(keyvals.values())
 
        stmt = 'DELETE FROM {} WHERE {}' \
               .format(self._table_name,' AND '.join([col + '=?' for col in column_names]))
 
        self._conn.cursor().execute(stmt, params)
    
    def process_activity(self, product_id: int, quantity: int, activator_id: int, date: str):
        product = self.find(id=product_id)
        product = product[0]
        current_quantity = product.quantity

        if quantity > 0:  
            new_quantity = current_quantity + quantity
        else:  
            if current_quantity + quantity < 0:
                return  
            new_quantity = current_quantity + quantity

        stmt_update_quantity = """
            UPDATE products
            SET quantity = ?
            WHERE id = ?
        """
        self._conn.execute(stmt_update_quantity, (new_quantity, product_id))
        
        activity_stmt = """
            INSERT INTO activities (product_id, quantity, activator_id, date)
            VALUES (?, ?, ?, ?)
        """
        self._conn.execute(activity_stmt, (product_id, quantity, activator_id, date))