import numpy as np
import pandas as pd

import anvil.email
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server

# This module follows the CRUD (Create, Read, Update, Delete) structure

# ----------------------------- Create & Load tables ----------------------------------------------------


# ----------------------------- Read tables -------------------------------------------------------------

@anvil.server.callable
def read_ftx_table():
  table_ftx_portfolio = app_tables.ftx.search()
  #table_binance_portfolio = app_tables.binance.search(tables.order_by('value_actual'), q.any_of(nb_actual=q.greater_than(0), nb_last=q.greater_than(0)))
  return table_ftx_portfolio

@anvil.server.callable
def read_tradeexecution_table():
  return app_tables.trade_execution.search()

@anvil.server.callable
def read_tradeexecution_table_user(user):
  return app_tables.trade_execution.search(user=user)

@anvil.server.callable
def read_user_invests_table_user(user):
  return app_tables.user_invests.search(user=user)
  
# ----------------------------- Update tables -------------------------------------------------------------


def add_row_ftx(asset, price_asset, current_pos, value):
  app_tables.ftx.add_row(asset=asset, price=price_asset,number=current_pos, value=value)
  return

@anvil.server.callable
def add_row_tradeexecution(user, asset, price_asset, target_pos, current_pos, trade_direction, trail_stop, subaccount):
  app_tables.trade_execution.add_row(user=user, asset=asset, price=price_asset,target_pos=target_pos,current_pos=current_pos,trade_direction=trade_direction,market_order=True, trail_stop=trail_stop, subaccount=subaccount)
  return  

@anvil.server.callable
def add_row_tradeexecution_open(user, asset, price_asset, target_pos, current_pos, trade_direction, trail_stop):
  app_tables.trade_execution_open.add_row(user=user, asset=asset, price=price_asset,target_pos=target_pos,current_pos=current_pos,trade_direction=trade_direction,market_order=True, trail_stop=trail_stop)
  return  
  
# ----------------------------- Delete tables -------------------------------------------------------------

# delete all existing entries in table
@anvil.server.callable
def delete_tradeexecution_table():
  rows = app_tables.trade_execution.search()
  for row in rows:
    row.delete()
  #print('Trade execution table deleted!')
  return

# delete all existing entries in table
@anvil.server.callable
def delete_ftx_table():
  rows = app_tables.ftx.search()
  for row in rows:
    row.delete()
  print('FTX table deleted!')
  return