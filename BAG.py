from pgmpy.models import DiscreteBayesianNetwork
from pgmpy.factors.discrete import TabularCPD
from pgmpy.inference import VariableElimination

# Definizione della struttura del Bayesian Attack Graph
model = DiscreteBayesianNetwork()


nodi=['Remote_Attacker','Root_access_on_web_server','Root_access_on_email_server',
      'Firewall_1_bypass','Root_access_on_autentication_server','Root_access_on_business_server',
      'Firewall_2_bypass','Root_access_on_application_server','Root_access_on_Historian',
      'Firewall_3_bypass','Firewall_4_bypass','Root_access_on_Human_Interface_1',
      'Root_access_on_Human_Interface_2','PLC_1_control','PLC_2_control']

archi=[
    ("Remote_Attacker", "Root_access_on_web_server"),
    ("Remote_Attacker", "Root_access_on_email_server"),

    ("Root_access_on_web_server", "Firewall_1_bypass"),
    ("Root_access_on_email_server", "Firewall_1_bypass"),
    #layer 5 --> layer 4
    ("Firewall_1_bypass", "Root_access_on_autentication_server"),
    ("Firewall_1_bypass", "Root_access_on_business_server"),

    ("Root_access_on_autentication_server","Firewall_2_bypass"),
    ("Root_access_on_business_server", "Firewall_2_bypass"),
    #layer 4 --> layer 3
    ("Firewall_2_bypass", "Root_access_on_application_server"),
    ("Firewall_2_bypass", "Root_access_on_Historian"),

    ("Root_access_on_application_server", "Firewall_3_bypass"),
    ("Root_access_on_application_server", "Firewall_4_bypass"),

    ("Root_access_on_Historian", "Firewall_3_bypass"),
    ("Root_access_on_Historian", "Firewall_4_bypass"),

    #layer 3 --> layer finale
    #area geografica 1
    ("Firewall_3_bypass","Root_access_on_Human_Interface_1"),
    ("Root_access_on_Human_Interface_1","PLC_1_control"),
    
    #area geografica 2
    ("Firewall_4_bypass","Root_access_on_Human_Interface_2"),
    ("Root_access_on_Human_Interface_2","PLC_2_control")
]


model.add_nodes_from(nodi)
model.add_edges_from(archi)

# Definizione delle Tabelle di Probabilità Condizionata (CPT)
cpd_attacker = TabularCPD(variable="Remote_Attacker", variable_card=2, values=[[0.4], [0.6]])

cpd_web_server = TabularCPD(variable="Root_access_on_web_server", variable_card=2, 
                             values=[[1, 0.430], [0, 0.570]], 
                             evidence=["Remote_Attacker"], evidence_card=[2])

cpd_email_server = TabularCPD(variable="Root_access_on_email_server", variable_card=2, 
                               values=[[1, 0.529], [0, 0.471]], 
                               evidence=["Remote_Attacker"], evidence_card=[2])

cpd_firewall1 = TabularCPD(variable="Firewall_1_bypass", variable_card=2, 
                            values=[[1, 0.273, 0.273, 0.075], [0, 0.727, 0.727, 0.925]], 
                            evidence=["Root_access_on_web_server", "Root_access_on_email_server"], evidence_card=[2, 2])

cpd_auth_server = TabularCPD(variable="Root_access_on_autentication_server", variable_card=2, 
                              values=[[1, 0.529], [0, 0.471]], 
                              evidence=["Firewall_1_bypass"], evidence_card=[2])


cpd_business_server = TabularCPD(variable="Root_access_on_business_server", variable_card=2, 
                                  values=[[1, 0.529], [0, 0.471]], 
                                  evidence=["Firewall_1_bypass"], evidence_card=[2])

cpd_firewall2 = TabularCPD(variable="Firewall_2_bypass", variable_card=2, 
                            values=[[1, 0.003, 0.003, 0.001], [0, 0.997, 0.997, 0.999]], 
                            evidence=["Root_access_on_autentication_server","Root_access_on_business_server"], evidence_card=[2, 2])


cpd_application_server=TabularCPD(variable="Root_access_on_application_server", variable_card=2,
                                  values=[[1,0.529],[0, 0.471]],
                                  evidence=["Firewall_2_bypass"],evidence_card=[2])

cpd_historian=TabularCPD(variable="Root_access_on_Historian", variable_card=2,
                                  values=[[1,0.529],[0, 0.471]],
                                  evidence=["Firewall_2_bypass"],evidence_card=[2])


cpd_firewall3 = TabularCPD(variable="Firewall_3_bypass", variable_card=2, 
                            values=[[1, 0.684, 0.684, 0.468], [0, 0.316, 0.316, 0.532]], 
                            evidence=["Root_access_on_application_server","Root_access_on_Historian"], evidence_card=[2,2])

cpd_firewall4 = TabularCPD(variable="Firewall_4_bypass", variable_card=2, 
                            values=[[1, 0.003, 0.003, 0.001], [0, 0.997, 0.997, 0.999]], 
                            evidence=["Root_access_on_application_server","Root_access_on_Historian"], evidence_card=[2,2])



cpd_hmi1 = TabularCPD(variable="Root_access_on_Human_Interface_1", variable_card=2, 
                       values=[[1, 0.529], [0, 0.471]], 
                       evidence=["Firewall_3_bypass"], evidence_card=[2])



cpd_hmi2 = TabularCPD(variable="Root_access_on_Human_Interface_2", variable_card=2, 
                       values=[[1, 0.795], [0, 0.205]], 
                       evidence=["Firewall_4_bypass"], evidence_card=[2])


cpd_plc1 = TabularCPD(variable="PLC_1_control", variable_card=2, 
                       values=[[1, 0.003], [0, 0.997]], 
                       evidence=["Root_access_on_Human_Interface_1"], evidence_card=[2])
cpd_plc2 = TabularCPD(variable="PLC_2_control", variable_card=2, 
                       values=[[1, 0.003], [0, 0.997]], 
                       evidence=["Root_access_on_Human_Interface_2"], evidence_card=[2])

# Aggiunta delle CPT al modello
model.add_cpds(cpd_attacker, cpd_web_server, cpd_email_server, cpd_firewall1, 
               cpd_auth_server,cpd_business_server, cpd_firewall2, cpd_application_server, 
               cpd_historian, cpd_firewall3, cpd_firewall4,
               cpd_hmi1, cpd_hmi2, cpd_plc1, cpd_plc2)

# Verifica della consistenza del modello
assert model.check_model(), "Il modello non è valido!"

# Visualizzazione della struttura del modello
print("Struttura del Bayesian Attack Graph:")
print(model.edges())

# Visualizzazione delle CPT
def print_cpts(model):
    for cpd in model.get_cpds():
        print(f"CPD di {cpd.variable}:")
        print(cpd)
        print("\n")

print_cpts(model)


print('\n')
inference = VariableElimination(model)

result_1= inference.query(variables=['PLC_1_control']) #probabilità non condizionata PLC_1
print(result_1)

result_2 = inference.query(variables=['PLC_2_control']) #probabilità non condizionata PLC_2
print(result_2)



#esempi di inferenza
result_with_Att_1 = inference.query(variables=['PLC_1_control'], evidence={"Remote_Attacker": 1}) 
#esempio inferenza causale
print(result_with_Att_1)

result_with_Att_2 = inference.query(variables=['PLC_2_control'], evidence={"Remote_Attacker": 1}) 
#esempio inferenza causale
print(result_with_Att_2)




result_diagnostic_1=inference.query(variables=['Root_access_on_autentication_server'], evidence={"PLC_1_control": 1}) 
#esempio di inferenza diagnostica: si vede la probabilità che l'autentication server sia stato 
#compromesso per compromettere il PLC_1 che è l'evidenza
print(result_diagnostic_1)



result_diagnostic_2=inference.query(variables=['Firewall_4_bypass'], evidence={"PLC_2_control": 1}) 
#esempio di inferenza diagnostica: si vede la probabilità che il Firewall 4 sia stato 
#superato per compromettere il PLC_2 che è l'evidenza
print(result_diagnostic_2)


