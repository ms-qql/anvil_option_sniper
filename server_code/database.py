import anvil.server
#anvil.server.connect("server_HNGZQG4YD5RGP4RHLZWC5K4W-7FLNBR6EIYFWI2XW")

import psycopg2
import numpy as np
import pandas as pd
from psycopg2.extensions import register_adapter, AsIs
psycopg2.extensions.register_adapter(np.int64, psycopg2._psycopg.AsIs)

from . import date_time
#from modules.date_time import convert_date_time_str_datetime



######## database ############################################################################################################


# This module follows the CRUD (Create, Read, Update, Delete) structure

DATABASE_URL = 'postgres://eaileurm:tWoagYMv75XTNESLMAp_mbCV3eGW3i_r@manny.db.elephantsql.com/eaileurm'
  
# Init and SQL orders
CREATE_OB_CALL_TABLE = """CREATE TABLE IF NOT EXISTS ob_call (id SERIAL, expiration TEXT, strike REAL, type TEXT, best_bid REAL, bid_amount REAL, mark_price REAL, mark_iv REAL, best_ask REAL, ask_amount REAL, delta REAL);"""
CREATE_OB_PUT_TABLE = """CREATE TABLE IF NOT EXISTS ob_put (id SERIAL, expiration TEXT, strike REAL, type TEXT, best_bid REAL, bid_amount REAL, mark_price REAL, mark_iv REAL, best_ask REAL, ask_amount REAL, delta REAL);"""


SELECT_ALL_ROWS_OB_CALL_TABLE = "SELECT * FROM ob_call;"
SELECT_EXPIRATION_ROWS_OB_CALL_TABLE = "SELECT * FROM ob_call WHERE (expiration = %s) ORDER BY expiration;"
SELECT_LAST_X_ROWS_OB_CALL_TABLE = "SELECT * FROM ob_call ORDER BY strike DESC LIMIT "

SELECT_ALL_ROWS_OB_PUT_TABLE = "SELECT * FROM ob_put;"
SELECT_EXPIRATION_ROWS_OB_PUT_TABLE = "SELECT * FROM ob_put WHERE (expiration = %s) ORDER BY expiration;"
SELECT_LAST_X_ROWS_OB_PUT_TABLE = "SELECT * FROM ob_put ORDER BY strike DESC LIMIT "

ADD_ROW_OB_CALL_TABLE = """INSERT INTO ob_call (expiration, strike, type, best_bid, bid_amount, mark_price, mark_iv, best_ask, ask_amount, delta) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);"""
ADD_ROW_OB_PUT_TABLE = """INSERT INTO ob_put (expiration, strike, type, best_bid, bid_amount, mark_price, mark_iv, best_ask, ask_amount, delta) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);"""

DELETE_OB_CALL_TABLE = "DELETE FROM ob_call;"
DELETE_OB_PUT_TABLE = "DELETE FROM ob_put;"

dict_keys_ob_call = ['index', 'expiration', 'strike', 'type', 'best_bid', 'bid_amount', 'mark_price', 'mark_iv', 'best_ask', 'ask_amount', 'delta']
dict_keys_ob_put = ['index', 'expiration','strike', 'type', 'best_bid', 'bid_amount', 'mark_price', 'mark_iv', 'best_ask', 'ask_amount', 'delta']

                                                                        
connection = psycopg2.connect(DATABASE_URL)

# ----------------------------- Create & Load tables ----------------------------------------------------

@anvil.server.callable
def create_table():
    print('Create table')
    with connection:
        with connection.cursor() as cursor:         
            cursor.execute(CREATE_OB_CALL_TABLE)            
            cursor.execute(CREATE_OB_PUT_TABLE)                
    return  


@anvil.server.callable
def store_ob_call_table(file, table_name):
  with anvil.media.TempFile(file) as file_name:
    last_row = read_table_last_X(table_name,1)
    print('table name: ', table_name)
    print('last row', last_row[0])
    last_date = last_row[0]['time'] # check last date in database
    df = pd.read_csv(file_name, sep=',')
    df = df.replace({pd.np.nan: None})
    print('File: ', df.tail(2))
    df['time'] = df.apply(lambda row : date_time.convert_date_time_str_datetime(row['time_in'], 'world'), axis = 1) # convert date_time format into standard world format
    #print('time: ', df['time'])
    #delete_table(table_name)
    for d in df.to_dict(orient="records"):
      if d['time'] > last_date: # Only update if newer than last date in database      
        add_row_os_input(table_name, d['time'], d['index_price'], d['iv'], d['rv'], d['spread'], d['er'], d['trend'], d['skew'], d['iv_7'], d['max_7'], d['min_7'], d['rv_7'], d['iv_20'], d['max_20'], d['min_20'], d['rv_20'], 
                                    d['iv_30'], d['max_30'], d['min_30'], d['rv_30'], d['iv_60'], d['max_60'], d['min_60'], d['rv_60'], d['iv_90'], d['max_90'], d['min_90'], d['rv_90'], d['iv_180'], d['max_180'], d['min_180'], d['rv_180'])
        #print('row added')
    return    

@anvil.server.callable
def store_os_strategies_table(file, table_name):
  with anvil.media.TempFile(file) as file_name:
    df = pd.read_csv(file_name, sep=',')
    df = df.replace({pd.np.nan: None})
    print('File: ', df.tail(2))
    for d in df.to_dict(orient="records"): 
      add_row_os_strategies(table_name, d['strategy'], d['vola_min'], d['vola_max'], d['dir_min'], d['dir_max'])
      #print('row added')
    return    


# ----------------------------- Read tables -------------------------------------------------------------
  
@anvil.server.callable
def read_table(table_name): # combined query for all tables
  # possible selections: oi, funding, ls, liqs, vol, lending, price_spot, price_perp 
    #print('Selection: ', table_name)
    with connection:
        with connection.cursor() as cursor:
          if table_name.lower() == 'ob_call':
            db_command = SELECT_ALL_ROWS_OB_CALL_TABLE
            dict_keys_selection = dict_keys_ob_call       
          elif table_name.lower() == 'ob_put':
            db_command = SELECT_ALL_ROWS_OB_PUT_TABLE
            dict_keys_selection = dict_keys_ob_put                                           
          else:
            return []
          #print(db_command)
          cursor.execute(db_command)
          tuples = cursor.fetchall()
          list_dicts = []
          for i in range(len(tuples)):
            list_dicts.append(dict(zip(dict_keys_selection, tuples[i])))
          #print(list_dicts)
          return list_dicts  
  
@anvil.server.callable
def read_table_expiration(table_name, expiration): # combined query for all tables
    with connection:
        with connection.cursor() as cursor:
          if table_name.lower() == 'ob_call':
            db_command = SELECT_EXPIRATION_ROWS_OB_CALL_TABLE
            dict_keys_selection = dict_keys_ob_call       
          elif table_name.lower() == 'ob_put':
            db_command = SELECT_EXPIRATION_ROWS_OB_PUT_TABLE
            dict_keys_selection = dict_keys_ob_put                                           
          else:
            return []
          #print(db_command)
          cursor.execute(db_command, (expiration,))
          tuples = cursor.fetchall()
          list_dicts = []
          for i in range(len(tuples)):
            list_dicts.append(dict(zip(dict_keys_selection, tuples[i])))
          #print(list_dicts)
          return list_dicts          
  
@anvil.server.callable
def read_table_last_X(table_name, number): # combined query for all tables
  # possible selections: oi, funding, ls, liqs, vol, lending, price_spot, price_perp 
    print('Table: ', table_name)
    with connection:
        with connection.cursor() as cursor:
          if table_name.lower() == 'ob_call':
            db_command = SELECT_LAST_X_ROWS_OB_CALL_TABLE + str(number) + ";"
            dict_keys_selection = dict_keys_ob_call       
          elif table_name.lower() == 'ob_put':
            db_command = SELECT_LAST_X_ROWS_OB_PUT_TABLE + str(number) + ";"
            dict_keys_selection = dict_keys_ob_put                                            
          else:
            return []
          #print(db_command)
          cursor.execute(db_command)
          tuples = cursor.fetchall()
          list_dicts = []
          for i in range(len(tuples)):
            list_dicts.append(dict(zip(dict_keys_selection, tuples[i])))
          #print(list_dicts)
          return list_dicts            


          
# ----------------------------- Update tables -------------------------------------------------------------


# add row to table
@anvil.server.callable
def add_row_ob_table(table_name, expiration, strike, type, best_bid, bid_amount, mark_price, mark_iv, best_ask, ask_amount, delta):
    with connection:
        with connection.cursor() as cursor:
            #print('Add row: ',table_name, time)
        
            if table_name.lower() == 'ob_call':
              db_command = ADD_ROW_OB_CALL_TABLE 
            elif table_name.lower() == 'ob_put':
              db_command = ADD_ROW_OB_PUT_TABLE                                  
            else:
              return []            
            
            #print(db_command)
            cursor.execute(db_command, (expiration, strike, type, best_bid, bid_amount, mark_price, mark_iv, best_ask, ask_amount, delta))
    return

  
@anvil.server.callable
def add_df_ob_table(df, table_name):
    for d in df.to_dict(orient="records"):
      add_row_ob_table(table_name, d['expiration'], d['strike'], d['type'], d['best_bid'], d['bid_amount'], d['mark_price'], d['mark_iv'], d['best_ask'], d['ask_amount'], d['delta'])
    return
        
# ----------------------------- Delete tables -------------------------------------------------------------

@anvil.server.callable
def delete_ob_table(table_name):
    with connection:
        with connection.cursor() as cursor:
            
            if table_name.lower() == 'ob_call':
              db_command = DELETE_OB_CALL_TABLE 
            elif table_name.lower() == 'ob_put':
              db_command = DELETE_OB_PUT_TABLE                                  
            else:
              return []  
                        
            cursor.execute(db_command)
   

# ------ Support Functions ---------------------------------------------------------------------------------------




