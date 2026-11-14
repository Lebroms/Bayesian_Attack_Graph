# Bayesian Attack Graph of an industrial control network

A Bayesian attack graph (BAG) that estimates how likely a remote attacker is to take control of the PLCs of a multi-layer industrial network. It is built in Python with [pgmpy](https://pgmpy.org/).

## The network

The network comes from the course assignment (`outline_BAG.pdf`). It has four layers, and firewalls filter the traffic between them:

- **Layer 5**: servers reachable from the internet. Firewall 1 separates them from layer 4.
- **Layer 4**: the business network used by employees. Firewall 2 separates it from layer 3.
- **Layer 3**: a buffer between the business network and the control devices. Firewalls 3 and 4 lead to the two zones below.
- **Layers 2–0**: the industrial control devices, split across two geographic zones, each with an HMI and a PLC.

Once the attacker controls a device in one layer, they can exploit a firewall to reach the layer below, but they cannot go back up.

| Node | Device | Exploit probability |
|---|---|---|
| Root access on the web server (layer 5) | Windows Server 2003 | 0.570 |
| Root access on the email server (layer 5) | Windows Server 2003 | 0.471 |
| Firewall 1 bypass | Fortinet | 0.727 |
| Root access on the authentication server (layer 4) | Windows Vista | 0.471 |
| Root access on the business server (layer 4) | Windows Server 2008 | 0.471 |
| Firewall 2 bypass | Check Point | 0.997 |
| Root access on the application server (layer 3) | Windows XP | 0.471 |
| Root access on the Historian (layer 3) | Cisco Ultra | 0.471 |
| Firewall 3 bypass (zone 1) | Palo Alto Networks | 0.316 |
| Firewall 4 bypass (zone 2) | Palo Alto Networks | 0.997 |
| Root access on HMI 1 | Movicon | 0.471 |
| Root access on HMI 2 | Movicon | 0.205 |
| PLC 1 control | Siemens SIMATIC S7 | 0.997 |
| PLC 2 control | Schneider Electric Modicon M221/M241/M251 | 0.997 |

## The model

```mermaid
flowchart TD
    ATT([Remote attacker]) --> WEB[Web server]
    ATT --> MAIL[Email server]
    WEB --> FW1{{Firewall 1}}
    MAIL --> FW1
    FW1 --> AUTH[Authentication server]
    FW1 --> BUS[Business server]
    AUTH --> FW2{{Firewall 2}}
    BUS --> FW2
    FW2 --> APP[Application server]
    FW2 --> HIST[Historian]
    APP --> FW3{{Firewall 3}}
    HIST --> FW3
    APP --> FW4{{Firewall 4}}
    HIST --> FW4
    FW3 --> HMI1[HMI 1]
    FW4 --> HMI2[HMI 2]
    HMI1 --> PLC1[(PLC 1 control)]
    HMI2 --> PLC2[(PLC 2 control)]
```

- **Nodes** are binary security states: root access on a device, bypass of a firewall or control of a PLC. The root node is the presence of a remote attacker, with a prior probability of 0.6. The two leaves, PLC 1 control and PLC 2 control, are the top events.
- **Edges** stand for a known vulnerability of the child device, looked up in the [NIST National Vulnerability Database](https://nvd.nist.gov/). Its exploit probability comes from the CVSS v3 exploitability metrics: P = 2.11 × AV × AC × PR × UI, which is the exploitability sub-score (8.22 × AV × AC × PR × UI) divided by its maximum value (3.89).
- **Conditional probability tables**: a node is false when all its parents are false. Firewalls 1–4 have two parents combined with an OR gate (noisy-OR), so either path is enough. For example, Firewall 1 is bypassed with probability 0.727 from one compromised server and 1 − (1 − 0.727)² ≈ 0.925 from both.
- **Inference** uses variable elimination.

## Results

Output of `BAG.py`:

| Query | PLC 1 | PLC 2 |
|---|---|---|
| P(PLC control), with an attacker prior of 0.6 | 0.034 | 0.039 |
| P(PLC control \| attacker present), causal inference | 0.057 | 0.065 |

The PLCs cannot be compromised without the attacker, so P(PLC control) grows linearly with the attacker prior: it is the prior times the causal value above. The presentation plots this relationship.

Diagnostic inference:

- If PLC 1 is compromised, the authentication server was compromised with probability 0.654. Firewall 2 can also be bypassed through the business server.
- If PLC 2 is compromised, Firewall 4 was bypassed with probability 1, because it is the only way into zone 2.

## Repository structure

```text
Bayesian_Attack_Graph/
├── BAG.py                 # Network, CPTs and inference queries
├── requirements.txt
├── outline_BAG.pdf        # Course assignment (in Italian)
└── presentation_BAG.pdf   # Project presentation (in Italian)
```

Code comments are in Italian.

## Setup and usage

Python 3.10–3.14 is required by the pinned version of pgmpy.

```bash
git clone https://github.com/Lebroms/Bayesian_Attack_Graph.git
cd Bayesian_Attack_Graph
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python BAG.py
```

The script checks the model, prints the edges and the conditional probability tables, then runs the queries in the results above.

## Team

Team project for the course *Digital Twins per il Controllo, l'Automazione e la Predictive Maintenance* (Digital Twins for Control, Automation and Predictive Maintenance; MSc in Intelligent Systems Engineering, Università Campus Bio-Medico di Roma, 2024/25), developed by Gianluca Barnaba, Luca Scorza and Federico Principi.
