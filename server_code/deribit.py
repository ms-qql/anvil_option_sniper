import asyncio
import websockets
import json
import pandas as pd
import nest_asyncio
nest_asyncio.apply()


class trade_deribit:

    def __init__(self, user='user1_ms', live=True):

        if not live:
            self.url = 'wss://test.deribit.com/ws/api/v2'
        elif live:
            self.url = 'wss://www.deribit.com/ws/api/v2'
        else:
            raise Exception('live must be a bool, True=real, False=paper')

        self.df_api = pd.DataFrame({'user': ['user1_ms', 'user2_jf','user3_qq', 'user4_arf','user5_anf','user6_als','user7_ber'],
                                    'api_key': ['yxlzl_yv','EHpzK935','','','','',''],
                                    'api_secret': ['S4YU6gGbkYJ37vOf_10kL_vmHlVJQOZdG4R_QHcMX2Y','Hey9X1j-UnN8CEpic4VSPmc_55-GVy9p_TMzyFiHfiI','','','','','']})
        # Name Jörg: QQL_Bot
        #self.read_api_key_secret(user)
        self.api_data = self.read_api_key_secret(user)
        #print('APIs:',  self.api_data)

        self.client_id = self.api_data['api_key']
        self.client_secret = self.api_data['api_secret']

        self.auth_creds = {
              "jsonrpc" : "2.0",
              "id" : 0,
              "method" : "public/auth",
              "params" : {
                "grant_type" : "client_credentials",
                "client_id" : self.client_id,
                "client_secret" : self.client_secret
              }
            }
        self.test_creds()

        self.msg = {
            "jsonrpc": "2.0",
            "id": 0,
            "method": None,
        }        

    def read_api_key_secret(self, user):
      filt_api = self.df_api['user'] == user
      df_api_user = self.df_api.loc[filt_api]
      api_user = {'api_key': df_api_user['api_key'].iat[-1], 'api_secret': df_api_user['api_secret'].iat[-1]}
      return api_user        
        
    async def pub_api(self, msg):
        async with websockets.connect(self.url) as websocket:
            await websocket.send(msg)
            while websocket.open:
                response = await websocket.recv()
                return json.loads(response)

    async def priv_api(self, msg):
        async with websockets.connect(self.url) as websocket:
            await websocket.send(json.dumps(self.auth_creds))
            while websocket.open:
                response = await websocket.recv()
                await websocket.send(msg)
                response = await websocket.recv()
                break
            return json.loads(response)

    @staticmethod
    def async_loop(api, message):
        try:
            return asyncio.get_event_loop().run_until_complete(api(message))
        except RuntimeError as ex:
            if "There is no current event loop in thread" in str(ex):
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                return asyncio.get_event_loop().run_until_complete(api(message))

    def test_creds(self):
        response = self.async_loop(self.pub_api, json.dumps(self.auth_creds))
        if 'error' in response.keys():
            raise Exception(f"Auth failed with error {response['error']}")
        else:
            print("Auth creds are good, it worked")
         
    def round_nearest(self, a, MinClip):
        return round(float(a) / MinClip) * MinClip
        
    def get_price_asset(self, asset):
        asset_name = asset.lower()+"_usd"
        params = {"index_name" : asset_name}        
        self.msg["method"] = "public/get_index_price"
        self.msg["params"] = params          

        response = self.async_loop(self.pub_api, json.dumps(self.msg))  
        #print(response)
        return response['result']['index_price']
        
        
    def get_order_book_perp(self, asset='BTC'):
        asset_name = asset.upper()+"-PERPETUAL"
        params = {"instrument_name" : asset_name, "depth" : 25 }        
        self.msg["method"] = "public/get_order_book"
        self.msg["params"] = params        

        response = self.async_loop(self.pub_api, json.dumps(self.msg))        


        bids = pd.DataFrame(response['result']['bids'])
        asks = pd.DataFrame(response['result']['asks'])
        book = pd.merge(bids, asks, left_index=True, right_index=True)
        book = book.rename({"0_x":"Bid Price","1_x":"Bid Amount", "0_y":"Ask Price","1_y":"Ask Amount"}, axis='columns')
        return book
        
        
    def get_order_book_option(self, asset='BTC', date='29DEC23', strike=30000, type='C'):

        asset_name = asset.upper() + '-' + date + '-' + str(strike) + '-' + type
        params = {"instrument_name" : asset_name }        
        self.msg["method"] = "public/get_order_book"
        self.msg["params"] = params        

        response = self.async_loop(self.pub_api, json.dumps(self.msg))
        return response

        
    def get_order_book_instrument(self, asset='BTC', date='29DEC23', strike=30000, type='C'):

        asset_name = asset.upper() + '-' + date + '-' + str(strike) + '-' + type
        params = {"instrument_name" : asset_name }        
        self.msg["method"] = "public/get_book_summary_by_instrument"
        self.msg["params"] = params        

        response = self.async_loop(self.pub_api, json.dumps(self.msg))
        return response        

    def get_order_book_summary(self, asset='BTC', kind='option', date='', strike='', type=''):
        '''Date, Strike, Type are used to filter results for specific parameters'''

        params = {"currency": asset.upper(), "kind": kind.lower()}        
        self.msg["method"] = "public/get_book_summary_by_currency"
        self.msg["params"] = params        

        response = self.async_loop(self.pub_api, json.dumps(self.msg))
        
        df_in = pd.DataFrame(response['result'])        
        df = df_in.loc[df_in['volume'] > 0.0]    
        # Filter Dates
        if date:
            filt = df['instrument_name'].str.contains(date)        
            df_date = df.loc[filt]
        else:
            df_date = df

        # Filter Strikes
        if strike:
            filt = df_date['instrument_name'].str.contains(str(strike))        
            df_strike = df_date.loc[filt]
        else:
            df_strike = df_date       

        # Filter Types
        if type:
            opt_type = '-C' if type == 'Call' else '-P' if type == 'Put' else ('-'+type)      
            filt = df_strike['instrument_name'].str.contains(str(opt_type))        
            df_type = df_strike.loc[filt]
        else:
            df_type = df_strike  

        df_response = df_type
        return df_response
        
        
    def get_auto_price(self, instrument, side):
        quote = self.get_quote(instrument)
        #print(quote) #'bid_iv': 64.41, 'best_bid_price': 0.007, 'best_bid_amount': 12.9, 'best_ask_price': 0.008, 'best_ask_amount': 10.5, 'ask_iv': 67.65}
        best_bid = quote['best_bid_price']
        best_ask = quote['best_ask_price']
        mark_price = quote['mark_price']
        spread = best_ask - best_bid
        print(f"Best Bid: {best_bid}, Best Ask: {best_ask}, Mark Price: {mark_price}, Spread: {spread}")
        min_tick = 0.0005
        min_spread = 2 * min_tick
        if spread <= min_spread:
            auto_price = best_bid if side=='sell' else best_ask
        elif spread <= (3 * min_spread):
            auto_price_raw = (best_bid + mark_price)/2 if side=='sell' else (best_ask + mark_price)/2
            auto_price = round(self.round_nearest(auto_price_raw, min_tick),4)
        else:
            print('Wide spread, mark price used')
            auto_price = round(self.round_nearest(mark_price, min_tick),4)            
        return auto_price

        
    def market_order(self, instrument, amount, direction):
        params = {
                "instrument_name" : instrument,
                "amount" : amount,
                "type" : "market"}

        if (direction.lower() == 'long') or (direction.lower() == 'buy'):
            side = 'buy'
        elif (direction.lower() == 'short') or (direction.lower() == 'sell'):
            side = 'sell'
        else:
            raise ValueError('direction must be long (buy) or short (sell)')

        self.msg["method"] = f"private/{side}"
        self.msg["params"] = params

        response = self.async_loop(self.priv_api, json.dumps(self.msg))

        return response


    def limit_order(self, instrument, amount, direction, price, post_only=False, reduce_only=False):
        params = {
            "instrument_name": instrument,
            "amount": amount,
            "type": "limit",
            "price": price,
            "post_only":  post_only,
            "reduce_only": reduce_only

        }
        if (direction.lower() == 'long') or (direction.lower() == 'buy'):
            side = 'buy'
        elif (direction.lower() == 'short') or (direction.lower() == 'sell'):
            side = 'sell'
        else:
            raise ValueError('direction must be long (buy) or short (sell)')

        self.msg["method"] = f"private/{side}"
        self.msg["params"] = params
        response = self.async_loop(self.priv_api, json.dumps(self.msg))
        return response

    
    def execute_trade_option(self,date, strike, type, amount, direction, price='', order_type='auto', asset='BTC', post_only=False, reduce_only=False):    
        opt_type = '-C' if type == 'Call' else '-P' if type == 'Put' else ('-'+type)          
        instrument = asset.upper() + '-' + date + '-' + str(strike) + opt_type 
        
            
        if (direction.lower() == 'long') or (direction.lower() == 'buy'):
            side = 'buy'
        elif (direction.lower() == 'short') or (direction.lower() == 'sell'):
            side = 'sell'
        else:
            raise ValueError('direction must be long (buy) or short (sell)')
            
        if (order_type.lower() == 'market'):
            params = {
                "instrument_name" : instrument,
                "amount" : amount,
                "type" : "market"}
            
        elif order_type.lower() == 'auto':
            auto_price = self.get_auto_price(instrument, side)
            print('Auto Order Price: ', auto_price)
            params = {            
                "instrument_name": instrument,
                "label": instrument,                
                "amount": amount,
                "type": "limit",
                "price": auto_price,
                "post_only":  post_only,
                "reduce_only": reduce_only}     
                    
        else:
            params = {
                "instrument_name": instrument,
                "label": instrument,                    
                "amount": amount,
                "type": "limit",
                "price": price,
                "post_only":  post_only,
                "reduce_only": reduce_only}
            
        self.msg["method"] = f"private/{side}"
        self.msg["params"] = params
        print(self.msg)
        response = self.async_loop(self.priv_api, json.dumps(self.msg))
        #response = self.msg
        return response
    
    def adapt_trade_option(self, asset, date, strike, type, amount=0.0, price=None):    
        opt_type = '-C' if type == 'Call' else '-P' if type == 'Put' else ('-'+type)          
        instrument = asset.upper() + '-' + date + '-' + str(strike) + opt_type 
        
        if price:   
            params = {
                "instrument_name": instrument,
                "label": instrument,                    
                "amount": amount,
                "price": price}
                #"advanced": "usd"}
        else:
            params = {
                "instrument_name": instrument,
                "label": instrument,                    
                "amount": amount}
                #"advanced": "usd"}            
            
        self.msg["method"] = "private/edit_by_label"
        self.msg["params"] = params
        #display(self.msg)
        response = self.async_loop(self.priv_api, json.dumps(self.msg))
        #response = ''
        return response
    
    def cancel_order_option(self, asset, date, strike, type):    
        opt_type = '-C' if type == 'Call' else '-P' if type == 'Put' else ('-'+type)          
        instrument = asset.upper() + '-' + date + '-' + str(strike) + opt_type 

        params = {
            "instrument_name": instrument,
            "type": "all"}
         
        self.msg["method"] = "private/cancel_all_by_instrument"
        self.msg["params"] = params
        response = self.async_loop(self.priv_api, json.dumps(self.msg))
        return response
    
    
    def cancel_all_orders_option(self, asset='BTC'):    
        
        params = {
            "currency": asset,
            "kind": "option"}
         
        self.msg["method"] = "private/cancel_all_by_currency"
        self.msg["params"] = params
        response = self.async_loop(self.priv_api, json.dumps(self.msg))
        return response    
    
    # market data methods
    def get_data(self, instrument, start, end, timeframe):
        params =  {
                "instrument_name": instrument,
                "start_timestamp": start,
                "end_timestamp": end,
                "resolution": timeframe
            }

        self.msg["method"] = "public/get_tradingview_chart_data"
        self.msg["params"] = params

        data = self.async_loop(self.pub_api, json.dumps(self.msg))
        return data

    '''def get_orderbook(self, instrument, depth=5):
        params = {
            "instrument_name": instrument,
            "depth": depth
        }
        self.msg["method"] = "public/get_order_book"
        self.msg["params"] = params

        order_book = self.async_loop(self.pub_api, json.dumps(self.msg))
        return order_book'''

    def get_quote(self, instrument):
        params = {
            "instrument_name": instrument
        }
        self.msg["method"] = "public/ticker"
        self.msg["params"] = params
        quote = self.async_loop(self.pub_api, json.dumps(self.msg))
        print(quote)

        return quote['result']#['last_price']

    #account methods
    def account_summary(self, currency="BTC", extended=True):
        params = {
            "currency": currency,
            "extended": extended
        }

        self.msg["method"] = "private/get_account_summary"
        self.msg["params"] = params
        summary = self.async_loop(self.priv_api, json.dumps(self.msg))
        return summary

    def toggle_margin(self, user_id=False, enabled=True, dry_run=True):
        """user_id	Id of a (sub)account - by default current user id is used
        enabled	Whether PM or SM should be enabled - PM while true, SM otherwise
        dry_run	If true request returns the result without switching the margining model."""

        params = {
            "user_id": user_id,
            "enabled": enabled,
            "dry_run": dry_run
        }
        self.msg["method"] = "private/toggle_portfolio_margining"
        self.msg["params"] = params
        margin = self.async_loop(self.priv_api, json.dumps(self.msg))
        print('Margin: ', margin)
        return margin['result']  
    
    def get_collateral(self, currency="BTC", extended=True):
        result = self.account_summary(currency=currency, extended=extended)
        return result['result']['balance']  

    def get_equity(self, currency="BTC", extended=True):
        result = self.account_summary(currency=currency, extended=extended)
        return result['result'] ['equity']     
     
  

    def get_total_equity(self, extended=True):
        equity_btc = self.get_equity("BTC")
        price_btc = self.get_price_asset('BTC')   
        equity_eth = self.get_equity("ETH")
        price_eth = self.get_price_asset('ETH')
        total_equity_usd = equity_btc * price_btc + equity_eth * price_eth
        equity = {'equity_btc': equity_btc, 'equity_eth': equity_eth, 'equity_total': total_equity_usd} 
        print('Equities: ', equity)
        return equity
        #return total_equity_usd
    
    def get_option_pos(self, currency='BTC', kind="option"):
        params = {
            "currency": currency,
            "kind": kind
        }
        self.msg["method"] = "private/get_positions"
        self.msg["params"] = params
        positions = self.async_loop(self.priv_api, json.dumps(self.msg))
        return positions
        
    def get_perp_pos(self, instrument, kind="future"):
        params = {
            "instrument_name": instrument,
            "kind": kind
        }
        self.msg["method"] = "private/get_positions"
        self.msg["params"] = params
        positions = self.async_loop(self.priv_api, json.dumps(self.msg))
        return positions

    def get_option_open_orders(self, currency='BTC', kind="option"):
        params = {
            "currency": currency,
            "kind": kind
        }
        self.msg["method"] = "private/get_open_orders_by_currency"
        self.msg["params"] = params
        orders = self.async_loop(self.priv_api, json.dumps(self.msg))
        return orders

    def available_instruments(self, currency, kind="future", expired=False):
        params = {
            "currency": currency,
            "kind": kind,
            "expired": expired
        }

        self.msg["method"] = "public/get_instruments"
        self.msg["params"] = params
        resp = self.async_loop(self.pub_api, json.dumps(self.msg))
        instruments = [d["instrument_name"] for d in resp['result']]
        return instruments    
    
