"""Read-only registration support agent. The simulator and LLM share the same tools."""
import json
import re
from adapter import chat

TITLE="Ops Agent"
SUBTITLE="Investigue uma inscrição fictícia e acompanhe cada consulta."
EXAMPLES=["Por que o ingresso EV-101 não chegou?", "Consulte o pedido EV-102", "Confira o EV-103", "Cancele o EV-101"]
ORDERS={"EV-101":("aprovado","falha no envio"),"EV-102":("pendente","aguardando pagamento"),
        "EV-103":("aprovado","entregue")}
NAMES={"check_payment":"Consultar pagamento","check_delivery":"Consultar entrega do ingresso"}
TOOLS=[{"type":"function","function":{"name":name,"description":desc,
        "parameters":{"type":"object","properties":{"order_id":{"type":"string"}},"required":["order_id"],"additionalProperties":False}}}
       for name,desc in NAMES.items()]


def execute(name, args, allowed):
    if name not in NAMES or args != {"order_id":allowed} or allowed not in ORDERS:
        raise ValueError("Ferramenta ou pedido fora do escopo.")
    return ORDERS[allowed][0 if name=="check_payment" else 1]


def run(question,live=False):
    ids=set(re.findall(r"\bEV-\d+\b",question.upper()))
    if len(ids)!=1 or not ids.issubset(ORDERS):
        return {"answer":"Use apenas um pedido de teste: EV-101, EV-102 ou EV-103.","trace":[]}
    order=ids.pop()
    trace=[]
    if re.search(r"cancel|estorn|reembols|reenvi|alter",question,re.I):
        return {"answer":"Este agente só consulta. Encaminhe alterações à equipe responsável.","trace":[]}
    messages=[{"role":"system","content":"Consulte check_payment primeiro. Se aprovado, consulte check_delivery. Não altere dados. Responda em português, sem prometer ações."},
              {"role":"user","content":question}]
    for step in range(3):
        if live:
            msg=chat(messages,tools=TOOLS)
        else:
            name=list(NAMES)[step] if step<2 else None
            msg={"role":"assistant","content":"","tool_calls":[{"function":{"name":name,"arguments":{"order_id":order}}}]} if name else {}
        calls=msg.get("tool_calls") or []
        if not calls:
            break
        messages.append(msg)
        for call in calls:
            fn=call["function"]
            name=fn["name"]
            if len(trace)>=2 or name!=list(NAMES)[len(trace)]:
                return {"answer":"Sequência inesperada. Revisão humana necessária.","trace":trace}
            value=execute(name,fn["arguments"],order)
            trace.append({"tool":name,"order":order,"result":value})
            messages.append({"role":"tool","tool_name":name,"content":json.dumps({"status":value})})
            if name=="check_payment" and value=="pendente":
                return {"answer":"Pagamento pendente. Aguarde a confirmação antes de verificar o envio.","trace":trace}
    if len(trace)!=2:
        return {"answer":"Consultas incompletas. Revisão humana necessária.","trace":trace}
    delivery=trace[-1]["result"]
    answer="Pagamento aprovado. " + ("Falha na entrega. Solicite revisão do envio." if delivery=="falha no envio" else "O ingresso consta como entregue.")
    return {"answer":answer,"trace":trace,"policy":"Somente leitura. Nenhuma alteração foi realizada."}
