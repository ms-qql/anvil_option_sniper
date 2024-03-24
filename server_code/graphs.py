import anvil.email
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

import anvil.server
import anvil.media
import json

import numpy as np
import pandas as pd
import datetime
import dateutil.parser
from datetime import datetime, date, timedelta
import time
import plotly.graph_objects as go
#import math
from . import date_time
#from . import datatable
from . import database
from . import coincall



######## graphs ############################################################################################################
strategies = ['usd_jpy_gbp','eur_gbp_usd','eur_gbp_jpy','usd_jpy_eur_gbp','usd_jpy_gbp_eur']

# chart titles
charttitle_structure = 'Option Structure Curve' 

# ------ Support Functions ---------------------------------------------------------------------------------------


# ------ Show Graphs ---------------------------------------------------------------------------------------

@anvil.server.callable
def update_structure_chart(asset, expiration_date, type):  
  expiration = expiration_date + "T08:00:00"

  print(f'Asset: {asset}, Expiration: {expiration}, Type: {type}')
  # ----------- Query Option Chain -------------------------
  df_oc = coincall.get_option_chain_instrument(asset, expiration, type)
  df_oc = df_oc.sort_values(by='strike', ascending=True)
  active_strike = (df_oc['askSize'] > 0.0) & (df_oc['bidSize'] > 0.0) # & (df_oc['strike'] <= df_oc['underlyingPrice'])
  df_oc = df_oc.loc[active_strike]  
 
  x_axis = df_oc['strike']

  fig = go.Figure(go.Scatter(
          x = x_axis, 
          y = df_oc['bid'],
          mode = 'lines',
          name = 'Bid'))
  fig.add_trace(go.Scatter(
          x = x_axis, 
          y = df_oc['markPrice'],
          mode = 'lines',
          name = 'Mark Price'))  
  fig.add_trace(go.Scatter(
          x = x_axis, 
          y = df_oc['ask'],
          mode = 'lines',
          name = 'Ask'))   

  fig.update_layout(
      title = charttitle_structure,
      legend={'orientation':'h'},
      paper_bgcolor= 'white', #Aussenrand,
      plot_bgcolor= 'white') #'#363636') # specify layout
  fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='silver',zeroline=True, zerolinewidth=2, zerolinecolor='silver')

  return fig.to_json() 


@anvil.server.callable
def get_mispriced_single_option(asset, expiration_date, type):  
  min_spread = 2.0
  max_bid_ask_spread = 20
  expiration = expiration_date + "T08:00:00"
  print(f'Asset: {asset}, Expiration: {expiration}, Type: {type}')
  # ----------- Query Option Chain -------------------------
  df_oc = coincall.get_option_chain_instrument(asset, expiration, type)
  df_oc = df_oc.sort_values(by='strike', ascending=True)
  #print('Mispriced Options',df_imbalance_add)
  #df_imbalance_add['askIvPct'] = df_imbalance_add['askIv'] * 100
  #df_imbalance_add['markIvPct'] = df_imbalance_add['markIv'] * 100
  #df_imbalance_add['bidIvPct'] = df_imbalance_add['bidIv'] * 100  

  # Calc spreads
  spread_ask_abs = (df_oc['markPrice'] - df_oc['ask'])
  df_oc['spread_ask'] = spread_ask_abs.divide(df_oc['markPrice'], fill_value=0) * 100
  df_oc.loc[df_oc['spread_ask'] < 0.0, 'spread_ask'] = 0.0 # Change neg. values to 0
  
  spread_bid_abs = (df_oc['bid'] - df_oc['markPrice'])
  df_oc['spread_bid'] = spread_bid_abs.divide(df_oc['markPrice'], fill_value=0) * 100
  df_oc.loc[df_oc['spread_bid'] < 0.0, 'spread_bid'] = 0.0 # Change neg. values to 0  
  
  spread_bid_ask_abs = (df_oc['ask'] - df_oc['bid'])
  df_oc['spread_bid_ask'] = spread_bid_ask_abs.divide(df_oc['markPrice'], fill_value=0) * 100  
  
  # filter data
  high_bid_price = (df_oc['bid'] > df_oc['markPrice']) & (df_oc['bidSize'] > 0.0) & (df_oc['spread_bid'] > min_spread) #& (df_oc['spread_bid_ask'] < max_bid_ask_spread)
  low_ask_price = (df_oc['ask'] < df_oc['markPrice']) & (df_oc['askSize'] > 0.0) & (df_oc['spread_ask'] > min_spread) #& (df_oc['spread_bid_ask'] < max_bid_ask_spread)
  df_imbalance_add = df_oc.loc[high_bid_price | low_ask_price]
  
  df_imbalance = df_imbalance_add[['symbol', 'bid','markPrice','ask','spread_bid','spread_ask','spread_bid_ask','bidSize','askSize']].copy()  
  #df_imbalance = df_imbalance_add[['symbol', 'bidIvPct','bidSize','markIvPct','askIvPct','bidSize','bid','ask','spread_bid','spread_ask']].copy()

  return df_imbalance #.to_markdown()  


@anvil.server.callable
def get_mispriced_options(assets, expiration_dates, type):  
  # Create empty DF's
  df_imbalances = coincall.create_df()
  for asset in assets:
    for expiration_date in expiration_dates:
      #expiration = expiration_date + "T08:00:00"
      try:
        df_add = get_mispriced_single_option(asset, expiration_date, type)
        df_imbalances = pd.concat([df_imbalances, df_add], ignore_index=True)
      except:
        print('No data for: ', expiration_date)
        
  return df_imbalances.to_markdown() 