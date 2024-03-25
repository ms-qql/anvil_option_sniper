import anvil.server
import anvil.media

import pandas as pd
import numpy as np
import json
import datetime

from coincall import User, Public, Futures, Options, Referral

api_key = 'mOBoxW/zSFxWYVCOydmmmRCyXubmcVDTEnDQ/UqYP2M='
api_secret_key = 'NihmD8lA8RnEzcMfI/mwZDxhzIS/r/GSC7b849akk5I='


def iso_to_unix(iso_time):
    dt = datetime.datetime.fromisoformat(iso_time)
    unix_time = int(dt.timestamp())
    return unix_time

# Function to convert Unix time (in milliseconds) to ISO 8601 format
def unix_to_iso(unix_time_ms):
    # Convert milliseconds to seconds
    unix_time_s = unix_time_ms #/ 1000
    # Convert to datetime object
    dt = datetime.datetime.utcfromtimestamp(unix_time_s)
    # Convert to ISO 8601 format
    return dt.isoformat()

## Load Modules
publicApi = Public.PublicAPI()
userApi = User.UserAPI(api_key, api_secret_key)
optionApi = Options.OptionsAPI(api_key, api_secret_key)
#print(userApi.get_user_info())

## Get Option Chain
def get_option_chain(symbol = "BTCUSD", expiration = "2024-03-12T09:00:00"):
    expiration_unix = iso_to_unix(expiration) * 1000
    order_chain = optionApi.get_options_by_endtime(index = symbol, endTime = expiration_unix)
    df_order_chain = pd.json_normalize(order_chain['data'])
    #display(df_order_chain.columns)
    #display('Order Chain: ', df_order_chain)
    return df_order_chain

def get_option_chain_instrument(symbol = "BTCUSD", expiration = "2024-03-29T09:00:00", instrument = 'call'):
    instrument = instrument.lower()
    df_opt_chain = get_option_chain(symbol, expiration)
    substring = 11 if instrument == 'call' else 10 # identify length of substring to be deleted for call and put
    print(df_opt_chain.columns)
    df_oc_call = df_opt_chain[['strike',instrument+'Option.symbol', instrument+'Option.lastPrice',instrument+'Option.ask', instrument+'Option.askIv', instrument+'Option.askSize', instrument+'Option.bid', instrument+'Option.bidIv', instrument+'Option.bidSize', instrument+'Option.markPrice', instrument+'Option.markIv', instrument+'Option.volume', instrument+'Option.openInterest', instrument+'Option.delta',instrument+'Option.underlyingPrice',instrument+'Option.userPosition']]
    df_oc_call.columns = [col[substring:] if col.startswith(instrument+'Option.') else col for col in df_oc_call.columns] # remove call prefix in column names
    return df_oc_call
    
## Get Order Book
def get_order_book(symbol = 'BTCUSD-29MAR24-73000-P'):
    order_book = optionApi.get_depth(symbol = symbol)
    df_order_book = pd.json_normalize(order_book['data'])
    #display(df_order_chain.columns)
    #display('Order Chain: ', df_order_chain)
    return df_order_book


## Get Option Instruments
def get_option_instruments(symbol = "BTCUSD", expiration = "2024-03-22T09:00:00", instrument = 'call'):
    symbol = symbol[:-3] # remove last 3 letters USD
    expiration_unix = iso_to_unix(expiration) * 1000
    instruments = optionApi.get_instruments(base = symbol)
    instrument_type = 'C' if instrument.lower() == 'call' else 'P'
    
    df_instruments = pd.json_normalize(instruments['data'])
    expiration_selected = (df_instruments['expirationTimestamp'] == expiration_unix) # filter selected date
    type_selected = (df_instruments['symbolName'].str[-1:] == instrument_type) # filter selected instrument type
    df_instruments = df_instruments.loc[expiration_selected & type_selected]
    #display('Instruments: ', df_instruments)
    return df_instruments

## Get Option Dates
@anvil.server.callable
def get_option_dates(symbol = "BTCUSD", instrument = 'call', last_date = '2024-06-30'):
    symbol_short = symbol[:-3] # remove last 3 letters USD
    expiration = last_date + 'T09:00:00'
    expiration_unix = iso_to_unix(expiration) * 1000
    instruments = optionApi.get_instruments(base = symbol_short)
    instrument_type = 'C' if instrument.lower() == 'call' else 'P'
    df_instruments = pd.json_normalize(instruments['data'])
    expiration_selected = (df_instruments['expirationTimestamp'] <= expiration_unix) # filter selected dates
    type_selected = (df_instruments['symbolName'].str[-1:] == instrument_type) # filter selected instrument type
    df_instruments = df_instruments.loc[expiration_selected & type_selected]
    df_instruments = df_instruments.sort_values(by='expirationTimestamp', ascending=True) 
    df_instruments['option_date'] = df_instruments['symbolName'].str.replace(symbol, '').str.slice(1, 8) # remove symbol and keep date
    df_instruments.loc[df_instruments['option_date'].str[-1:] == '-', 'option_date'] = df_instruments['option_date'].str.slice(0, -1) # remove last '-' if there (for dates before 10th of month)
    df_instruments['option_date'] = pd.to_datetime(df_instruments['option_date'])
    df_instruments['option_date_new'] = df_instruments['option_date'].dt.strftime('%Y-%m-%d')
    date_list = list(set(df_instruments['option_date']))
    #date_list_dt = pd.to_datetime(date_list)
    #date_list = date_list_dt.strftime('%Y-%m-%d')
    print('Dates: ', date_list)
    return date_list

## Create emptry df
def create_df():
    col_names =  ['symbol', 'bid','markPrice','ask','spread_bid','spread_ask','spread_bid_ask','bidSize','askSize']
    #col_names =  ['symbol', 'bidIvPct','bidSize','markIvPct','askIvPct','bidSize','bid','ask','spread_bid','spread_ask'] #['strike', 'symbol', 'lastPrice', 'ask', 'askIv', 'askSize', 'bid', 'bidIv', 'bidSize', 'markPrice', 'volume', 'openInterest', 'delta', 'underlyingPrice', 'userPosition'] 
    df  = pd.DataFrame(columns = col_names)
    return df
