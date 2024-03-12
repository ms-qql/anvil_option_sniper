import anvil.server
import anvil.media


######## Imports ############################################################################################################

import anvil.server
import anvil.email

import numpy as np
import pandas as pd
import math
import json
import asyncio
import nest_asyncio
nest_asyncio.apply()

import plotly.graph_objects as go

from . import database 
from . import deribit
from . import coincall
#from modules.database import create_table, read_table, add_row_ob_table, delete_ob_table, add_df_ob_table, read_table_expiration
#from modules.deribit import trade_deribit



######## Main  ############################################################################################################


# ----------------------------- Own support functions -------------------------------------------------------------

def replace_endings(list_to_replace,text_to_replace,replace_with):
    return [item.replace(item[len(item) - len(text_to_replace):],replace_with) for item in list_to_replace] 

@anvil.server.callable
def send_a_message(subj,txt):
  anvil.email.send(to=["manfred@aikq.com"],subject=subj,text=txt)

  
# ----------------------------- Execute Trade -------------------------------------------------------------

@anvil.server.callable
def  execute_trade(strategy, expiration, strike_price, direction, type, size, order_price, asset, order_type, users):
  print(f"Strategy {strategy} with order-type {order_type} and expiration on {expiration} and strike price {strike_price}")
  print(f"Direction {direction} with {type} type with order-price of {order_price} and size {size}")  
  for user in users:
    print('User: ', user)    
    asyncio.set_event_loop(asyncio.new_event_loop())
    client = deribit.trade_deribit(user)
    #result = 'Test User'
    result = client.execute_trade_option(expiration, strike_price, type, size, direction, order_price, order_type, asset)
    print('Result: ', result)
  return



# -------------------- All Positions and Orders Table -----------------------------------


def calc_price_range(asset, option_type):
  # Choose specific price range & steps for BTC and ETH
  if asset == 'ETH':
    price_step = 100
  else:
    price_step = 500 #1000

  if option_type == 'P':
    min_level = 0.6
    max_level = 1.05
  else:
    min_level = 0.95
    max_level = 1.4    
  return [price_step, min_level, max_level]
    

@anvil.server.callable
def select_option_values(asset, expiration, option_type):
  # Query all relevant call/put option prices and data
  # and store into the Call/Put Orderbook table
  
  print('Input: ', asset, expiration, option_type)
  table_name = 'ob_put'if option_type == 'P' else 'ob_call'
    
  db_ob = database.read_table_expiration(table_name, expiration)
  df_ob = pd.DataFrame(db_ob)
  print('Selected Expiration:', df_ob)
  return df_ob.to_markdown()
  #return db_ob



@anvil.server.callable
def query_option_prices(asset, expirations, option_type):
  # Query all relevant call/put option prices and data
  # and store into the Call/Put Orderbook table
  
  print('Input: ', asset, expirations, option_type)
  # Create the pandas DataFrame with column name is provided explicitly
  df_option_ob = pd.DataFrame(columns=['expiration','strike','type','best_bid','bid_amount','mark_price','mark_iv','best_ask','ask_amount','delta'])
  if option_type == 'P':
    delete_ob_table('ob_put') 
  else:   
    delete_ob_table('ob_call') 

  # Calculate price range values (min. - max. strike prices)
  price_range_values = calc_price_range(asset, option_type)
  price_step = price_range_values[0]
  min_level = price_range_values[1]
  max_level = price_range_values[2]
  
  # Create specific strike prices to request option data for
  asyncio.set_event_loop(asyncio.new_event_loop())
  client = deribit.trade_deribit()
  price_index = client.get_price_asset(asset)

  min_price = int(round((min_level * price_index/price_step),0) * price_step) # round to price steps
  max_price = int(round((max_level * price_index/price_step),0) * price_step) # round to price steps 
  print('Price Range: ',min_price, price_index, max_price)
  #print('DataFrame', df_option_ob)
  
  # Query data for all expirations in selection
  for expiration in expirations:  
    # Query data for all strike prices in selection
    for p in range(min_price, max_price, price_step):
      print('Query: ', asset, expiration, p, option_type)
      order_book = client.get_order_book_option(asset, expiration, p, option_type)  
      print(order_book['result'])      

      try:
        best_bid_price = order_book['result']['best_bid_price']
        best_bid_amount = order_book['result']['best_bid_amount']
        mark_price = order_book['result']['mark_price']
        mark_iv = round(order_book['result']['mark_iv'],4)
        best_ask_price = order_book['result']['best_ask_price']
        best_ask_amount = order_book['result']['best_ask_amount']
        delta = order_book['result']['greeks']['delta']    
        # add row to DF
        df_option_ob.loc[len(df_option_ob.index)] = [expiration, p, option_type, best_bid_price, best_bid_amount, mark_price, mark_iv, best_ask_price, best_ask_amount, delta]        
      except:
        best_bid_price = best_bid_amount = mark_price = mark_iv = best_ask_price = best_ask_amount = delta = 0.0

  if option_type == 'P':
    database.add_df_ob_table(df_option_ob, 'ob_put') # save DF in database   
  else: 
    database.add_df_ob_table(df_option_ob, 'ob_call') # save DF in database     
  print('Final DF: ', df_option_ob)        
  return


@anvil.server.callable
def get_equity(asset, users):
  # Get all equity for specific asset

  for user in users:
    print('User: ', user)    
    asyncio.set_event_loop(asyncio.new_event_loop())
    client = deribit.trade_deribit(user)
    response = client.get_equity(currency=asset)
    print('Equity BTC: ', response)
    response = client.get_total_equity()
    print('Total equities: ', response)    

  return

@anvil.server.callable
def get_positions(asset, users):
  # Get all positions for specific asset

  for user in users:
    print('User: ', user)    
    asyncio.set_event_loop(asyncio.new_event_loop())
    client = deribit.trade_deribit(user)
    response = client.get_option_pos(currency=asset)

    df = pd.json_normalize(response['result'])

  df_pos = df[['instrument_name', 'size','average_price','mark_price','total_profit_loss','delta','theta','vega']].copy()
  #print('Current Positions (dict):', df_pos)  
  return df_pos.to_markdown()
  #positions = df_pos.to_dict('records') # Transfor into dict for showing in repeating panel
  #print('Current Positions (dict):', positions)  
  #return positions.to_markdown()



@anvil.server.callable
def get_margin(users):
  # Get all positions for specific asset

  for user in users:
    print('User: ', user)    
    asyncio.set_event_loop(asyncio.new_event_loop())
    client = deribit.trade_deribit(user)
    response = client.toggle_margin(user_id=False, enabled=True, dry_run=True)

    df = pd.json_normalize(response['result'])
    print('DF Margin: ', df)

  return
  #df_pos = df[['instrument_name', 'size','average_price','mark_price','total_profit_loss','delta','theta','vega']].copy()
  #print('Current Positions (dict):', df_pos)  
  #return df_pos.to_markdown()


@anvil.server.callable
def get_open_orders(asset, users):
  # Get all open orders for specific asset
    
  for user in users:
    print('User: ', user)    
    asyncio.set_event_loop(asyncio.new_event_loop())
    client = deribit.trade_deribit(user) 
    response = client.get_option_open_orders(currency=asset)

    df = pd.json_normalize(response['result'])

  try:
    df_orders = df[['instrument_name','direction','amount','filled_amount','price','order_state','order_id']].copy()
  except:
    df_orders  = pd.DataFrame(columns = ['instrument_name','direction','amount','filled_amount','price','order_state','order_id'])
  print('DF open orders: ', df_orders)
  return df_orders.to_markdown()  
  #orders = df_orders.to_dict('records') # Transfor into dict for showing in repeating panel
  #print('Open Orders (dict):', orders)   
  #return orders

def calc_trade_pnl(legs, dir_leg, type_leg, size_leg, option_type, delta1_low, delta1_high, dte_open_low, dte_open_high, delta2_low, dte_close_low, dte_close_high, fridays_only):
    """ calc P&L for trades for specific leg """
    print(f"Leg {legs} - Direction {dir_leg} {type_leg} with delta of {delta1_low}, and size {size_leg} and dte_close High {dte_close_high} and Low {dte_close_low} with Fridays Only {fridays_only}")   
    df_trades_all = pd.DataFrame(read_backtest_trades(option_type, delta1_low, delta1_high, dte_open_low, dte_open_high, delta2_low, dte_close_low, dte_close_high, fridays_only)) # df for 1 leg only  
    df_trades_all['dir'] = np.where(df_trades_all['dte'] > dte_close_high, 'open', 'close') # mark as open if dte > max. time for closure
    if dir_leg == 'Long':
      df_trades_all['pnl_btc'] = np.where(df_trades_all['dir'].str.contains('open'),-float(size_leg) * df_trades_all['ask_price'],float(size_leg) * df_trades_all['bid_price']) # direction money flow, - = expense, + = income
    else:
      df_trades_all['pnl_btc'] = np.where(df_trades_all['dir'].str.contains('open'),float(size_leg) * df_trades_all['bid_price'],-float(size_leg) * df_trades_all['ask_price']) # direction money flow, - = expense, + = income  
    df_trades_all['leg'] = legs    
    print(df_trades_all.tail(3))

    filt = (df_trades_all['dte'] > dte_close_high)
    df_trades_open = df_trades_all.loc[filt] # trade opens based on days to expiration > dte2 high
    trades_list = df_trades_open['instrument'].unique()
    #print('Trades List: ', trades_list)

    filt = (df_trades_all['instrument'].isin(trades_list)) # extract all traded instruments
    df_trades_sub = df_trades_all.loc[filt] # trade opens based on days to expiration > dte2 high
    return df_trades_sub


def get_trades(strategy='Long_Call', legs=1, delta_range=10.0, dte1=14.0, dte2=14.0, holding_days=13.0, fridays_only=True, asset_selected='BTC', dir_leg1='Long', type_leg1='C', delta1=10, size_leg1=1.0, dir_leg2=None, type_leg2=None, delta2=None, size_leg2=None):
  """ Get all trade data based on selection; support functions for other queries """

  print(f"Strategy {strategy} with {legs} leg(s) with delta range of {delta_range}, dte {dte1} and Holding Days {holding_days}")
  # define vars and inputs
  option_type = ' put' if type_leg1.lower() == 'p' else ' call'
  # Calc ranges for delta and dte
  delta1_low = float(delta1)/100
  delta1_high = delta1_low + float(delta_range)/100 
  dte1_open_low = math.floor(float(dte1)) # round to lower int
  dte1_open_high = dte1_open_low + 1
  #print(f"delta1 low: {delta1_low}, high {delta1_high}")
  #print(f"dte1 low: {dte_open_low}, high {dte_open_high}")
  # get close trades based on DTE and Holding Days
  dte1_close_high = abs(int(dte1) - int(holding_days))
  dte1_close_low = abs(dte1_close_high-1)   
  last_row = pd.DataFrame(database.read_table_last_X('backtest',2)) # load exchange order data and convert to dataframe  
  print(last_row)


  if float(legs) < 2:
    print(f"Leg 1 - Direction {dir_leg1} {type_leg1} with delta of {delta1}, and size {size_leg1}")      
    delta2_low = ''
    df_trades = calc_trade_pnl(legs, dir_leg1, type_leg1, size_leg1, option_type, delta1_low, delta1_high, dte1_open_low, dte1_open_high, delta2_low, dte1_close_low, dte1_close_high, fridays_only)

  elif float(legs) >= 2:
    dte2_open_low = math.floor(float(dte2)) # round to lower int
    dte2_open_high = dte2_open_low + 1  
    delta2_low = 0.1  
    dte2_close_high = abs(int(dte2) - int(holding_days))
    dte2_close_low = abs(dte2_close_high-1)        
    print(f"Leg 1 - Direction {dir_leg1} {type_leg1} with delta of {delta1}, and size {size_leg1}")       
    print(f"Leg 2 - Direction {dir_leg2} {type_leg2} with delta of {delta2}, and size {size_leg2}") 
    df_trades_leg1 = calc_trade_pnl(1, dir_leg1, type_leg1, size_leg1, option_type, delta1_low, delta1_high, dte1_open_low, dte1_open_high, delta2_low, dte1_close_low, dte1_close_high, fridays_only)  
    option_type = ' put' if type_leg2.lower() == 'p' else ' call'
    df_trades_leg2 = calc_trade_pnl(2, dir_leg2, type_leg2, size_leg2, option_type, delta1_low, delta1_high, dte2_open_low, dte2_open_high, delta2_low, dte2_close_low, dte2_close_high, fridays_only)      
    df_trades = pd.concat([df_trades_leg1, df_trades_leg2], ignore_index=True)

  else:
    print('Wrong number of legs')
    df_trades_all = pd.DataFrame() # empty df
    df_trades_all.to_csv('ost_trades.csv')
    X_media = anvil.media.from_file('ost_trades.csv', 'csv', 'ost_trades_all.csv')  
    return X_media
   
  print(df_trades.tail(5))  

  return df_trades


@anvil.server.callable
def download_trades(strategy='Long_Call', legs=1, delta_range=10.0, dte1=14.0, dte2=14.0, holding_days=13.0, fridays_only=True, asset_selected='BTC', dir_leg1='Long', type_leg1='C', delta1=10, size_leg1=1.0, dir_leg2=None, type_leg2=None, delta2=None, size_leg2=None):
  """ Get all trade data based on selection """  
  
  df_trades = get_trades(strategy, legs, delta_range, dte1, dte2, holding_days, fridays_only, asset_selected, dir_leg1, type_leg1, delta1, size_leg1, dir_leg2, type_leg2, delta2, size_leg2)

  df_trades.to_csv('ost_trades.csv')
  X_media = anvil.media.from_file('ost_trades.csv', 'csv', 'ost_trades_all.csv')  
  return X_media

@anvil.server.callable
def get_trade_statistics(strategy='Long_Call', legs=1, delta_range=10.0, dte1=14.0, dte2=14.0, holding_days=13.0, fridays_only=True, asset_selected='BTC', dir_leg1='Long', type_leg1='C', delta1=10, size_leg1=1.0, dir_leg2=None, type_leg2=None, delta2=None, size_leg2=None):
  """ Get all trade data based on selection """  
  
  df_trades = get_trades(strategy, legs, delta_range, dte1, dte2, holding_days, fridays_only, asset_selected, dir_leg1, type_leg1, delta1, size_leg1, dir_leg2, type_leg2, delta2, size_leg2)

  print(f"Total P&L: {df_trades['pnl_btc'].sum()}, Mean P&L {df_trades['pnl_btc'].mean()}, Min P&L: {df_trades['pnl_btc'].min()}, Max. P&L: {df_trades['pnl_btc'].max()}")
  trade_statistics = {'total_pnl': df_trades['pnl_btc'].sum(), 'mean_pnl': df_trades['pnl_btc'].mean(), 'min_pnl': df_trades['pnl_btc'].min(), 'max_pnl': df_trades['pnl_btc'].max()}
  return trade_statistics
