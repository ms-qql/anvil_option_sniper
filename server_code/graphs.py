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



