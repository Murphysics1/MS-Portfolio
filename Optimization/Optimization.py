import pandas as pd
import pyomo.environ as pyo
from pyomo.opt import SolverFactory

#-------- Data Prep --------#

#Data Import
file_path = "AmazonData.xlsx"

df_location = pd.read_excel(file_path, sheet_name="Locations")
df_capacity = pd.read_excel(file_path, sheet_name="Capacity")
df_demand = pd.read_excel(file_path, sheet_name="Demand")
df_cost = pd.read_excel(file_path, sheet_name="Costs",index_col='Destination').T

#Locations Set
hub = df_location[df_location['Type']=='Hub']['Location'].to_list()
fc = df_location[df_location['Type']=='Focus City']['Location'].to_list()
center = df_location[df_location['Type']=='Center']['Location'].to_list()

#Create limit dictionaries
capacity_dict = dict(zip(df_capacity['City'], df_capacity['Capacity']))
demand_dict = dict(zip(df_demand['City'], df_demand['Demand']))

#Create cost sub matrices based on hub, fc, center relationship
#Note there are no fc to fc relationships due to objective function
#Convert to dictionaries with {(origin,destination):distination:cost} structure and remove paths not taken
hub_to_fc = df_cost.loc[hub, fc].stack().to_dict()
fc_to_center = df_cost.loc[fc, center].stack().to_dict()
hub_to_center = df_cost.loc[hub, center].stack().to_dict()



#print(hub_to_center)

#-------- Model --------#

#Initialize Model
model = pyo.ConcreteModel()

#Variables

model.x = pyo.Var(hub_to_fc.keys(), domain = pyo.NonNegativeReals)
model.z = pyo.Var(fc_to_center.keys(), domain = pyo.NonNegativeReals)
model.y = pyo.Var(hub_to_center.keys(), domain = pyo.NonNegativeReals)

#-------- Constraint Functions --------#

def hub_cap(m,hub):
    ''' 
    general example similar for center

    for (H,fc) in hub_to_fc:
        if H == hub:
            sum(model.x[hub,fc])
    
    H is all hubs
    '''
    return sum(m.x[hub,fc] for (H,fc) in hub_to_fc if H == hub) + \
           sum(m.y[hub,center] for (H,center) in hub_to_center if H == hub) <= capacity_dict[hub]

def foc_cap(m, fc):

    return sum(m.x[hub,fc] for (hub,F) in hub_to_fc if F==fc) <= capacity_dict[fc]

def fc_bal(m, fc):

    flow_in = sum(m.x[hub,fc] for (hub,F) in hub_to_fc if fc == F)
    flow_out = sum(m.z[fc,center] for (F,center) in fc_to_center if fc == F)

    return flow_in == flow_out

def demand(m,center):
    #demand met by flow from both hubs and fc

    return sum(m.y[hub,center] for (hub,C) in hub_to_center if C == center) +\
           sum(m.z[fc,center] for (fc,C) in fc_to_center if C == center) == demand_dict[center]


#Objective Function

model.obj = pyo.Objective(expr = pyo.summation(hub_to_fc, model.x) + 
                                 pyo.summation(hub_to_center, model.y) + 
                                 pyo.summation(fc_to_center, model.z), sense = pyo.minimize)

#Constraints

model.hub_capacity = pyo.Constraint(hub, rule = hub_cap)

#limit search due to a focus center having no arc for hub to fc

focus_with_arcs = [f for f in fc if any(F == f for (_,F) in hub_to_fc)]
model.focus_capacity = pyo.Constraint(focus_with_arcs, rule = foc_cap)

model.focus_city_balance = pyo.Constraint(fc, rule = fc_bal)

model.center_demand = pyo.Constraint(center, rule = demand) 

#-------- Solve --------#

#Ensure that glpk has been added to PATH as an environmental variable:
#Please visit https://sourceforge.net/projects/winglpk/ to retrieve the executable file

opt = SolverFactory('glpk')
results = opt.solve(model)

#-------- Display --------#
model.display()

print("\n----------------\n")
print(f'Termination Condition: {results.solver.termination_condition}')
print(f'Minimum total cost: ${pyo.value(model.obj)}')
print("\n----------------\n")

print("\n-------pprint visual ---------\n")
model.pprint()
print("\n------------------------------\n")

print("\n--- Optimal flows ---\n")

flows = []

for (hub,fc) in hub_to_fc:
    if pyo.value(model.x[hub,fc]) > 0:
        flows.append(["Hub -> Focus City",hub,fc,pyo.value(model.x[hub,fc]),df_cost.loc[hub, fc]])
for (fc,center) in fc_to_center:
    if pyo.value(model.z[fc,center]) > 0:
        flows.append(["Focus City -> Center",fc,center,pyo.value(model.z[fc,center]),df_cost.loc[fc, center]])
for (hub,center) in hub_to_center:
    if pyo.value(model.y[hub,center]) > 0:
        flows.append(["Hub -> Center ",hub,center,pyo.value(model.y[hub,center]),df_cost.loc[hub, center]])

cols = ["Type","Origin","Destination","Amount","Cost/Ton"]
flows_df = pd.DataFrame(flows, columns=cols)

flows_df["Total Cost"] = round(flows_df["Amount"] * flows_df["Cost/Ton"],2)

Total = flows_df['Total Cost'].sum()

T_Data = {'Type':'Total','Origin':'','Destination':'', 'Amount':'',	'Cost/Ton':'', 'Total Cost':Total}
T_Series = pd.Series(T_Data, name='Total')

Optimal_Flows_df = pd.concat([flows_df, T_Series.to_frame().T], ignore_index=True)

print(Optimal_Flows_df)
Optimal_Flows_df.to_csv("Optimal_Flows.csv", index= False)