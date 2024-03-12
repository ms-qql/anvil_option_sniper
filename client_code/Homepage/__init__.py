from ._anvil_designer import HomepageTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.media
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import time
import json

# Drop-down lists based on datatable entries
month_list = ['1','2','3','4','5','6','7','8','9','10','11','12']
day_list = ['1','2','3','4','5','6','7','8','9','10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31']
year_list = ['2021','2022','2023','2024']
asset_list = ['BTC','ETH']
user_list = [(user['user']) for user in app_tables.user_invests.search()]
multi_user_list = ['all_users','all_users_except_user1']
enhanced_user_list = multi_user_list + user_list
order_type_list = ['auto','limit','market']
nb_legs_list = ['1','2','3','4']
strategy_list_1l = ['Long_Call','Short_Call','Long_Put','Short_Put']
strategy_list_2l = ['Bull_Call_Spread','Bull_Put_Spread','Long_Risk_Reversal','Long_Straddle','Long_Strangle','Short_Straddle','Short_Strangle','Short_Risk_Reversal','Bear_Call_Spread','Bear_Put_Spread','Call_Ratio_Spread','Put_Ratio_Spread','Call_Ratio_Backspread','Put_Ratio_Backspread','Long_Calendar_Ratio','Short_Calendar_Ratio','Calendar_Call_Spread','Calendar_Put_Spread']
strategy_list_3l = ['Long_Call_Ladder','Long_Put_Ladder','Short_Call_Ladder','Short_Put_Ladder', 'Long_Call_Butterfly','Long_Put_Butterfly','Short_Call_Butterfly','Short_Put_Butterfly' ]
strategy_list_4l = ['Long_Call_Condor','Long_Put_Condor','Short_Call_Condor','Short_Put_Condor']
expiration_list = ['15MAR24','22MAR24','29MAR24','26APR24'] #,'15SEP23','22SEP23','29SEP23','6OCT23','13OCT23','20OCT23','27OCT23','3NOV23','10NOV23','17NOV23','24NOV23','1DEC23','8DEC23','15DEC23','22DEC23','29DEC23','29MAR24','28JUN24']
direction_list = ['Long','Short']
type_list = ['C','P']

class Homepage(HomepageTemplate):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)
    #anvil.server.call('create_backtest_table') # Only needed, if there are new tables
   
    self.asset_drop_down.items = asset_list 
    self.user_drop_down.items = enhanced_user_list       
    self.order_type_drop_down.items = order_type_list
    self.nb_legs_drop_down.items = nb_legs_list     
    self.strategy_drop_down.items = strategy_list_1l
    
    self.expiration_date_drop_down_leg_1.items = expiration_list
    self.type_drop_down_leg1.items = type_list
    self.direction_drop_down_leg1.items = direction_list    
    
    self.expiration_date_drop_down_leg_2.items = expiration_list
    self.type_drop_down_leg2.items = type_list
    self.direction_drop_down_leg2.items = direction_list      
    
    self.expiration_date_drop_down_leg_3.items = expiration_list
    self.type_drop_down_leg3.items = type_list
    self.direction_drop_down_leg3.items = direction_list    
    
    self.expiration_date_drop_down_leg_4.items = expiration_list
    self.type_drop_down_leg4.items = type_list
    self.direction_drop_down_leg4.items = direction_list 

    # Hide both ob tables
    self.call_ob_label.visible = False
    self.rt_call_ob.visible = False      
    self.put_ob_label.visible = False    
    self.rt_put_ob.visible = False      
    self.pos_label.visible = False      
    self.rt_positions.visible = False    
    self.order_label.visible = False  
    self.rt_orders.visible = False      
  

    # Hide all strategy images
    self.hide_images()   
    
    self.nb_legs_drop_down_change() # Only show selected legs
  # -------------- Own functions ----------------------------------  
  
  def convert_to_date(self, day, month, year):
    return datetime(int(year), int(month), int(day))
  
  def convert_to_date_world(self, day, month, year):
    if int(day) < 10:
      day_str = '0' + day
    else:
      day_str = day
    if int(month) < 10:
      month_str = '0' + month
    else:
      month_str = month
    date_world = year + '-' + month_str + '-' + day_str
    print('Chosen date: ', date_world)
    return date_world


  def hide_images(self):
    # Hide all strategy images
    self.bull_call_spread_image.visible = False
    self.bull_put_spread_image.visible = False    
    self.long_risk_reversal_image.visible = False
    self.long_straddle_image.visible = False    
    self.long_strangle_image.visible = False
    self.short_straddle_image.visible = False    
    self.short_strangle_image.visible = False
    self.short_risk_reversal_image.visible = False      
    self.bear_call_spread_image.visible = False
    self.bear_put_spread_image.visible = False    
    self.call_ratio_spread_image.visible = False
    self.put_ratio_spread_image.visible = False  
    self.call_ratio_backspread_image.visible = False
    self.put_ratio_backspread_image.visible = False      
    self.long_call_ladder_image.visible = False
    self.long_put_ladder_image.visible = False  
    self.short_call_ladder_image.visible = False
    self.short_put_ladder_image.visible = False  
    self.long_call_butterfly_image.visible = False
    self.long_put_butterfly_image.visible = False  
    self.short_call_butterfly_image.visible = False
    self.short_put_butterfly_image.visible = False  
    self.long_call_condor_image.visible = False
    self.long_put_condor_image.visible = False  
    self.short_call_condor_image.visible = False
    self.short_put_condor_image.visible = False     
    self.calendar_call_spread_image.visible = False
    self.calendar_put_spread_image.visible = False     
    self.long_calendar_ratio_image.visible = False
    return  

  def get_user(self):
    # Initial values for drop-down menu
    user_selection_list = ['user1_ms'] 
    # Update values in case new field in drop-down is selected
    if self.user_drop_down.selected_value:
      user_selected = self.user_drop_down.selected_value
    if user_selected == multi_user_list[0]: # all users
      user_selection_list = user_list
    elif user_selected == multi_user_list[1]: # all users except user1_ms
      user_selection_list = user_list[1:] # Remove user1_ms
    else:      
      user_selection_list = [user_selected]
    print('Users: ', user_selection_list)
    return user_selection_list 
  
  def get_legs(self):
    # Initial values for drop-down menu
    legs_selected = '1' 
    # Update values in case new field in drop-down is selected
    if self.nb_legs_drop_down.selected_value:
      legs_selected = self.nb_legs_drop_down.selected_value
    return legs_selected
  
  def get_strategy(self):
    # Initial values for drop-down menu
    strategy_selected = 'Long_Call' 
    # Update values in case new field in drop-down is selected
    if self.strategy_drop_down.selected_value:
      strategy_selected = self.strategy_drop_down.selected_value
    return strategy_selected
  
  def get_asset(self):
    # Initial values for drop-down menu
    asset_selected = 'BTC' 
    # Update values in case new field in drop-down is selected
    if self.asset_drop_down.selected_value:
      asset_selected = self.asset_drop_down.selected_value
    return asset_selected 

  def get_order_type(self):
    # Initial values for drop-down menu
    order_type_selected = 'auto' 
    # Update values in case new field in drop-down is selected
    if self.order_type_drop_down.selected_value:
      order_type_selected = self.order_type_drop_down.selected_value
    return order_type_selected     

  def show_leg(self, show_l2, show_l3, show_l4):
    self.label_leg2.visible = show_l2
    self.expiration_label_leg2.visible = show_l2
    self.expiration_date_drop_down_leg_2.visible = show_l2    
    self.strike_label_leg2.visible = show_l2    
    self.strike_text_box_leg2.visible = show_l2    
    self.direction_label_leg2.visible = show_l2    
    self.direction_drop_down_leg2.visible = show_l2    
    self.type_label_leg2.visible = show_l2    
    self.type_drop_down_leg2.visible = show_l2    
    self.size_label_leg2.visible = show_l2    
    self.size_text_box_leg2.visible = show_l2    
    self.order_price_label_leg2.visible = show_l2   
    self.order_price_text_box_leg2.visible = show_l2    
    self.delta_low_label_leg2.visible = show_l2   
    self.delta2_text_box.visible = show_l2     
    self.dte_label_leg2.visible = show_l2
    self.dte2_text_box.visible = show_l2
    
    self.label_leg3.visible = show_l3 
    self.expiration_label_leg3.visible = show_l3
    self.expiration_date_drop_down_leg_3.visible = show_l3    
    self.strike_label_leg3.visible = show_l3    
    self.strike_text_box_leg3.visible = show_l3    
    self.direction_label_leg3.visible = show_l3    
    self.direction_drop_down_leg3.visible = show_l3    
    self.type_label_leg3.visible = show_l3    
    self.type_drop_down_leg3.visible = show_l3    
    self.size_label_leg3.visible = show_l3    
    self.size_text_box_leg3.visible = show_l3    
    self.order_price_label_leg3.visible = show_l3   
    self.order_price_text_box_leg3.visible = show_l3    
        
    self.label_leg4.visible = show_l4
    self.expiration_label_leg4.visible = show_l4
    self.expiration_date_drop_down_leg_4.visible = show_l4    
    self.strike_label_leg4.visible = show_l4    
    self.strike_text_box_leg4.visible = show_l4    
    self.direction_label_leg4.visible = show_l4    
    self.direction_drop_down_leg4.visible = show_l4    
    self.type_label_leg4.visible = show_l4    
    self.type_drop_down_leg4.visible = show_l4    
    self.size_label_leg4.visible = show_l4    
    self.size_text_box_leg4.visible = show_l4    
    self.order_price_label_leg4.visible = show_l4   
    self.order_price_text_box_leg4.visible = show_l4    
        
    return
  
  def nb_legs_drop_down_change(self, **event_args):
    """This method is called when an item is selected"""
    legs_selected = self.get_legs()
    if legs_selected == '1':
          self.strategy_drop_down.items = strategy_list_1l
          self.show_leg(False,False,False)     
    elif legs_selected == '2':
          self.strategy_drop_down.items = strategy_list_2l
          self.show_leg(True,False,False)      
    elif legs_selected == '3':
          self.strategy_drop_down.items = strategy_list_3l
          self.show_leg(True,True,False)     
    elif legs_selected == '4':
          self.strategy_drop_down.items = strategy_list_4l   
          self.show_leg(True,True,True)     
    else:
          self.strategy_drop_down.items = []  

            
  def get_expiration_date_leg1(self):
    # Initial values for drop-down menu
    expiration_selected = expiration_list[0] # Use second expiration date
    # Update values in case new field in drop-down is selected
    if self.expiration_date_drop_down_leg_1.selected_value:
      expiration_selected = self.expiration_date_drop_down_leg_1.selected_value
    return expiration_selected 

  def get_type_leg1(self):
    # Initial values for drop-down menu
    type_selected = 'C' 
    # Update values in case new field in drop-down is selected
    if self.type_drop_down_leg1.selected_value:
      type_selected = self.type_drop_down_leg1.selected_value
    return type_selected    

  def get_direction_leg1(self):
    # Initial values for drop-down menu
    direction_selected = 'Long' 
    # Update values in case new field in drop-down is selected
    if self.direction_drop_down_leg1.selected_value:
      direction_selected = self.direction_drop_down_leg1.selected_value
    return direction_selected  
            
  def get_expiration_date_leg2(self):
    # Initial values for drop-down menu
    expiration_selected = expiration_list[0] # Use first expiration date
    # Update values in case new field in drop-down is selected
    if self.expiration_date_drop_down_leg_2.selected_value:
      expiration_selected = self.expiration_date_drop_down_leg_2.selected_value
    return expiration_selected 

  def get_type_leg2(self):
    # Initial values for drop-down menu
    type_selected = 'C' 
    # Update values in case new field in drop-down is selected
    if self.type_drop_down_leg2.selected_value:
      type_selected = self.type_drop_down_leg2.selected_value
    return type_selected    

  def get_direction_leg2(self):
    # Initial values for drop-down menu
    direction_selected = 'Long' 
    # Update values in case new field in drop-down is selected
    if self.direction_drop_down_leg2.selected_value:
      direction_selected = self.direction_drop_down_leg2.selected_value
    return direction_selected  
            
  def get_expiration_date_leg3(self):
    # Initial values for drop-down menu
    expiration_selected = expiration_list[0] # Use first expiration date
    # Update values in case new field in drop-down is selected
    if self.expiration_date_drop_down_leg_3.selected_value:
      expiration_selected = self.expiration_date_drop_down_leg_3.selected_value
    return expiration_selected 
    
  def get_type_leg3(self):
    # Initial values for drop-down menu
    type_selected = 'C' 
    # Update values in case new field in drop-down is selected
    if self.type_drop_down_leg3.selected_value:
      type_selected = self.type_drop_down_leg3.selected_value
    return type_selected    

  def get_direction_leg3(self):
    # Initial values for drop-down menu
    direction_selected = 'Long' 
    # Update values in case new field in drop-down is selected
    if self.direction_drop_down_leg3.selected_value:
      direction_selected = self.direction_drop_down_leg3.selected_value
    return direction_selected  
            
  def get_expiration_date_leg4(self):
    # Initial values for drop-down menu
    expiration_selected = expiration_list[0] # Use first expiration date
    # Update values in case new field in drop-down is selected
    if self.expiration_date_drop_down_leg_4.selected_value:
      expiration_selected = self.expiration_date_drop_down_leg_4.selected_value
    return expiration_selected 

  def get_type_leg4(self):
    # Initial values for drop-down menu
    type_selected = 'C' 
    # Update values in case new field in drop-down is selected
    if self.type_drop_down_leg4.selected_value:
      type_selected = self.type_drop_down_leg4.selected_value
    return type_selected    

  def get_direction_leg4(self):
    # Initial values for drop-down menu
    direction_selected = 'Long' 
    # Update values in case new field in drop-down is selected
    if self.direction_drop_down_leg4.selected_value:
      direction_selected = self.direction_drop_down_leg4.selected_value
    return direction_selected 

  
  def get_holding_days(self):
    # Initial values for drop-down menu
    holding_days = '14' 
    # Update values in case new text is entered into text filed
    if self.holding_days_text_box.text:
      holding_days = self.holding_days_text_box.text
    return float(holding_days)
  
  # Execute Trade
  def execute_button_click(self, **event_args):
    """This method is called when the button is clicked""" 
    asset_selected = self.get_asset()    
    user_selected = self.get_user()
    order_type_selected = self.get_order_type()   
    legs_selected = self.get_legs()
    strategy_selected = self.get_strategy()
    
    expiration_leg1 = self.get_expiration_date_leg1()
    type_leg1 = self.get_type_leg1()
    direction_leg1 = self.get_direction_leg1()    

    expiration_leg2 = self.get_expiration_date_leg2()
    type_leg2 = self.get_type_leg2()
    direction_leg2 = self.get_direction_leg2()      
    
    expiration_leg3 = self.get_expiration_date_leg3()
    type_leg3 = self.get_type_leg3()
    direction_leg3 = self.get_direction_leg3()    

    expiration_leg4 = self.get_expiration_date_leg4()
    type_leg4 = self.get_type_leg4()
    direction_leg4 = self.get_direction_leg4()   
    
    # Read all other input fields
    delta1 = self.delta1_text_box.text
    strike_price_leg1 = self.strike_text_box_leg1.text
    size_leg1 = self.size_text_box_leg1.text
    order_price_leg1 = self.order_price_text_box_leg1.text

    delta2 = self.delta2_text_box.text    
    strike_price_leg2 = self.strike_text_box_leg2.text
    size_leg2 = self.size_text_box_leg2.text
    order_price_leg2 = self.order_price_text_box_leg2.text     
    
    strike_price_leg3 = self.strike_text_box_leg3.text
    size_leg3 = self.size_text_box_leg3.text
    order_price_leg3 = self.order_price_text_box_leg3.text

    strike_price_leg4 = self.strike_text_box_leg4.text
    size_leg4 = self.size_text_box_leg4.text
    order_price_leg4 = self.order_price_text_box_leg4.text  
    

    print(f"Strategy {strategy_selected} with {legs_selected} leg(s) with expiration on {expiration_leg1} for {user_selected}")
    print(f"Leg 1 - Direction {direction_leg1} {type_leg1} with strike price {strike_price_leg1}, order-price of {order_price_leg1} and size {size_leg1}")    
    #print('Execute Leg 1:', user_selected)
    anvil.server.call('execute_trade', strategy_selected, expiration_leg1, strike_price_leg1, direction_leg1, type_leg1, size_leg1, order_price_leg1, asset_selected, order_type_selected,user_selected)    

    if int(legs_selected) >= 2:
      print(f"Strategy {strategy_selected} with {legs_selected} leg(s)  with expiration on {expiration_leg2}")
      print(f"Leg 2 - Direction {direction_leg2} with {type_leg2} with strike price {strike_price_leg2}, order-price of {order_price_leg2} and size {size_leg2}") 
      #print('Execute Leg 2:')
      anvil.server.call('execute_trade', strategy_selected, expiration_leg2, strike_price_leg2, direction_leg2, type_leg2, size_leg2, order_price_leg2, asset_selected, order_type_selected, user_selected)      

    if int(legs_selected) >= 3:
      print(f"Strategy {strategy_selected} with {legs_selected} leg(s) with expiration on {expiration_leg3}")
      print(f"Leg 3 - Direction {direction_leg3} with {type_leg3} with strike price {strike_price_leg3}, order-price of {order_price_leg3} and size {size_leg3}")    
      #print('Execute Leg 3:')
      anvil.server.call('execute_trade', strategy_selected, expiration_leg3, strike_price_leg3, direction_leg3, type_leg3, size_leg3, order_price_leg3, asset_selected, order_type_selected, user_selected)      

    if int(legs_selected) >= 4:      
      print(f"Strategy {strategy_selected} with {legs_selected} leg(s)  with expiration on {expiration_leg4}")
      print(f"Leg 2 - Direction {direction_leg4} with {type_leg4} with strike price {strike_price_leg4}, order-price of {order_price_leg4} and size {size_leg4}") 
      #print('Execute Leg 4:')
      anvil.server.call('execute_trade', strategy_selected, expiration_leg4, strike_price_leg4, direction_leg4, type_leg4, size_leg4, order_price_leg4, asset_selected, order_type_selected, user_selected)
       
    
  def update_graphs_button_click(self, **event_args):
    """This method is called when the button is clicked"""
      
    # Read input
    asset_selected = self.get_asset()      
    order_type_selected = self.get_order_type()   
    legs_selected = self.get_legs()
    strategy_selected = self.get_strategy()
    expiration_leg1 = self.get_expiration_date_leg1()
    type_leg1 = self.get_type_leg1()
    direction_leg1 = self.get_direction_leg1()  
    anvil.server.call('query_option_prices', asset_selected, expiration_list, 'C')  # Load Call data
    anvil.server.call('query_option_prices', asset_selected, expiration_list, 'P')  # Load Call data  
    
    self.repeating_panel_call_ob_table.items = anvil.server.call('select_option_values', asset_selected, expiration_leg1, 'C')  # Load Call data  
    self.repeating_panel_call_ob_table.items = anvil.server.call('select_option_values', asset_selected, expiration_leg1, 'P')  # Load Put data      
  



    '''
    # Read Check Boxes
    price_chart_checked = self.price_chart_check_box.checked    
    score_chart_checked = self.score_chart_check_box.checked  
    
    # Update Price Graph
    self.price_plot.visible = price_chart_checked
    if price_chart_checked:
      fig_json = anvil.server.call('update_price_chart',start_date_selected, asset_selected)
      self.price_plot.figure = json.loads(fig_json) #get data from server    
    # Update Score Summary Graph
    self.score_plot.visible = score_chart_checked
    if score_chart_checked:
      fig_json = anvil.server.call('update_score_chart',start_date_selected, end_date_selected, asset_selected, score_details_checked)
      self.score_plot.figure = json.loads(fig_json) #get data from server  '''

  def strategy_drop_down_change(self, **event_args):
    """This method is called when an item is selected"""
    strategy_selected = self.get_strategy()
    self.hide_images() # Hide all strategy images     
    
    # Leg 1
    if 'Short' in strategy_selected:
          self.direction_drop_down_leg1.selected_value = 'Short'
    else:
          self.direction_drop_down_leg1.selected_value = 'Long'      
    if 'C' in strategy_selected:
          self.type_drop_down_leg1.selected_value = 'C' 
    else:
          self.type_drop_down_leg1.selected_value = 'P' 
         
    # Leg 2
    if strategy_selected == 'Bull_Call_Spread':
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'C'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'C'   
          self.bull_call_spread_image.visible = True      
    elif strategy_selected == 'Bull_Put_Spread':
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'P'       
          self.bull_put_spread_image.visible = True       
    elif strategy_selected == 'Long_Risk_Reversal':
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'C'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'P'    
          self.long_risk_reversal_image.visible = True      
    elif (strategy_selected == 'Long_Straddle') or (strategy_selected == 'Long_Strangle'):
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'C'       
          self.long_straddle_image.visible = True           
          self.long_strangle_image.visible = True      
    elif (strategy_selected == 'Short_Straddle') or (strategy_selected == 'Short_Strangle'):
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'C'  
          self.short_straddle_image.visible = True    
          self.short_strangle_image.visible = True       
    elif strategy_selected == 'Short_Risk_Reversal':
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'C'  
          self.short_risk_reversal_image.visible = True            
    elif strategy_selected == 'Bear_Call_Spread':
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'C'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'C'    
          self.bear_call_spread_image.visible = True    
    elif strategy_selected == 'Bear_Put_Spread':
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'P'  
          self.bear_put_spread_image.visible = True          
    elif strategy_selected == 'Call_Ratio_Spread':
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'C'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'C'  
          self.call_ratio_spread_image.visible = True   
    elif strategy_selected == 'Put_Ratio_Spread':
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'P'  
          self.put_ratio_spread_image.visible = True      
    elif strategy_selected == 'Call_Ratio_Backspread':
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'C'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'C'  
          self.call_ratio_backspread_image.visible = True
    elif strategy_selected == 'Put_Ratio_Backspread':
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'P'        
          self.put_ratio_backspread_image.visible = True         
    elif strategy_selected == 'Calendar_Call_Spread':
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'C'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'C'  
          self.calendar_call_spread_image.visible = True
    elif strategy_selected == 'Calendar_Put_Spread':
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'P'        
          self.calendar_put_spread_image.visible = True       
    elif strategy_selected == 'Long_Calendar_Ratio':
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'C'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'C'  
          self.long_calendar_ratio_image.visible = True
    elif strategy_selected == 'Short_Calendar_Ratio':
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'P'        
          self.long_calendar_ratio_image.visible = True

    # Leg 3     
    if strategy_selected == 'Long_Call_Ladder':
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'C'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'C'  
          self.direction_drop_down_leg3.selected_value = 'Short'
          self.type_drop_down_leg3.selected_value = 'C'     
          self.long_call_ladder_image.visible = True      
    elif strategy_selected == 'Long_Put_Ladder':
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'P'   
          self.direction_drop_down_leg3.selected_value = 'Long'
          self.type_drop_down_leg3.selected_value = 'P'         
          self.long_put_ladder_image.visible = True         
    elif strategy_selected == 'Short_Call_Ladder':
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'C'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'C'  
          self.direction_drop_down_leg3.selected_value = 'Long'
          self.type_drop_down_leg3.selected_value = 'C'        
          self.short_call_ladder_image.visible = True
    elif strategy_selected == 'Short_Put_Ladder':
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'P'  
          self.direction_drop_down_leg3.selected_value = 'Short'
          self.type_drop_down_leg3.selected_value = 'P'        
          self.short_put_ladder_image.visible = True          
    elif strategy_selected == 'Long_Call_Butterfly':
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'C'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'C'  
          self.direction_drop_down_leg3.selected_value = 'Long'
          self.type_drop_down_leg3.selected_value = 'C'     
          self.long_call_butterfly_image.visible = True  
    elif strategy_selected == 'Long_Put_Butterfly':
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'P'   
          self.direction_drop_down_leg3.selected_value = 'Long'
          self.type_drop_down_leg3.selected_value = 'P'         
          self.long_put_butterfly_image.visible = True         
    elif strategy_selected == 'Short_Call_Butterfly':
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'C'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'C'  
          self.direction_drop_down_leg3.selected_value = 'Short'
          self.type_drop_down_leg3.selected_value = 'C'        
          self.short_call_butterfly_image.visible = True
    elif strategy_selected == 'Short_Put_Butterfly':
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'P'  
          self.direction_drop_down_leg3.selected_value = 'Short'
          self.type_drop_down_leg3.selected_value = 'P'        
          self.short_put_butterfly_image.visible = True        

    # Leg 4
    if strategy_selected == 'Long_Call_Condor':
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'C'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'C'  
          self.direction_drop_down_leg3.selected_value = 'Short'
          self.type_drop_down_leg3.selected_value = 'C'        
          self.direction_drop_down_leg4.selected_value = 'Long'
          self.type_drop_down_leg4.selected_value = 'C'     
          self.long_call_condor_image.visible = True
    elif strategy_selected == 'Long_Put_Condor':
          self.direction_drop_down_leg1.selected_value = 'Long'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Short'
          self.type_drop_down_leg2.selected_value = 'P'   
          self.direction_drop_down_leg3.selected_value = 'Short'
          self.type_drop_down_leg3.selected_value = 'P'  
          self.direction_drop_down_leg4.selected_value = 'Long'
          self.type_drop_down_leg4.selected_value = 'P'        
          self.long_put_condor_image.visible = True           
    elif strategy_selected == 'Short_Call_Condor':
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'C'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'C'  
          self.direction_drop_down_leg3.selected_value = 'Long'
          self.type_drop_down_leg3.selected_value = 'C'    
          self.direction_drop_down_leg4.selected_value = 'Short'
          self.type_drop_down_leg4.selected_value = 'C'        
          self.short_call_condor_image.visible = True  
    elif strategy_selected == 'Short_Put_Condor':
          self.direction_drop_down_leg1.selected_value = 'Short'
          self.type_drop_down_leg1.selected_value = 'P'     
          self.direction_drop_down_leg2.selected_value = 'Long'
          self.type_drop_down_leg2.selected_value = 'P'  
          self.direction_drop_down_leg3.selected_value = 'Long'
          self.type_drop_down_leg3.selected_value = 'P' 
          self.direction_drop_down_leg4.selected_value = 'Short'
          self.type_drop_down_leg4.selected_value = 'P'         
          self.short_put_condor_image.visible = True       

  
  def expiration_date_drop_down_leg_1_change(self, **event_args):
    """This method is called when an item is selected"""
    # Read input
    asset_selected = self.get_asset()      
    expiration_leg1 = self.get_expiration_date_leg1()  
    user_selected = self.get_user()    
    # Read Check Boxes
    call_table_checked = self.show_call_check_box.checked
    put_table_checked = self.show_put_check_box.checked  
    show_positions_checked = self.show_pos_check_box.checked

    # Hide both ob tables
    self.call_ob_label.visible = False
    self.put_ob_label.visible = False   
    self.pos_label.visible = False    
    self.rt_positions.visible = False     
    self.order_label.visible = False    
    self.rt_orders.visible = False  
        

    if call_table_checked:    
      self.call_ob_label.visible = True     
      self.rt_call_ob.visible = True        
      self.rt_call_ob.content = anvil.server.call('select_option_values', asset_selected, expiration_leg1, 'C')  # Load Call data 
    if put_table_checked:   
      self.put_ob_label.visible = True 
      self.rt_put_ob.visible = True      
      self.rt_put_ob.content = anvil.server.call('select_option_values', asset_selected, expiration_leg1, 'P')  # Load Put data       
    if show_positions_checked:    
      self.pos_label.visible = True      
      self.rt_positions.visible = True  
      self.rt_positions.content = anvil.server.call('get_positions', asset_selected, user_selected)  # Load position data        
      self.order_label.visible = True 
      self.rt_orders.visible = True  
      self.rt_orders.content = anvil.server.call('get_open_orders', asset_selected, user_selected)  # Load Orders   
       

  def get_positions_button_click(self, **event_args):
    """This method is called when the button is clicked"""
    self.rt_positions.visible = True
    # Read input
    user_selected = self.get_user()
    asset_selected = self.get_asset() 
    #self.rt_positions.content = anvil.server.call('get_positions', asset_selected, user_selected)  # Load position data      
    anvil.server.call('get_margin', user_selected)  # Load position data      
    anvil.server.call('get_equity', asset_selected, user_selected)  # Load position data  
    

  def file_loader_backtest_change(self, file, **event_args):
    """This method is called when a new file is loaded into this FileLoader"""
    anvil.server.call('store_backtest_table',file, 'backtest') # BTC        
    alert('check the Data Tables in the IDE', title='Data table has been upgraded')

  def button_1_click(self, **event_args):
    """This method is called when the backtest button is clicked"""
    pass
  
  def download_test_button_click(self, **event_args):
    """This method is called when the download backtest button is clicked"""
    asset_selected = self.get_asset()      
    legs_selected = self.get_legs()
    strategy_selected = self.get_strategy()
    
    expiration_leg1 = self.get_expiration_date_leg1()
    type_leg1 = self.get_type_leg1()
    direction_leg1 = self.get_direction_leg1()    

    expiration_leg2 = self.get_expiration_date_leg2()
    type_leg2 = self.get_type_leg2()
    direction_leg2 = self.get_direction_leg2()      

    # Read all other input fields
    delta1 = self.delta1_text_box.text
    size_leg1 = self.size_text_box_leg1.text

    delta2 = self.delta2_text_box.text    
    size_leg2 = self.size_text_box_leg2.text 

    delta_range = self.delta_range_text_box.text
    dte = self.dte_text_box.text
    holding_days = self.holding_days_text_box.text
    fridays_only_checked = self.fridays_only_check_box.checked
   
    print(f"Strategy {strategy_selected} with {legs_selected} leg(s) with delta range of {delta_range}, dte {dte} and Holding Day {holding_days}")

    if int(legs_selected) >= 2:
      x_media = anvil.server.call('download_trades', strategy_selected, legs_selected, delta_range, dte, holding_days, fridays_only_checked, asset_selected, direction_leg1, type_leg1, delta1, size_leg1, direction_leg2, type_leg2, delta2, size_leg2)     
      download(x_media)       
    else:   
      x_media = anvil.server.call('download_trades', strategy_selected, legs_selected, delta_range, dte, holding_days, fridays_only_checked, asset_selected, direction_leg1, type_leg1, delta1, size_leg1)   
      download(x_media) 












  













  










