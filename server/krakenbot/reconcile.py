def snapshot(api):
    return {'orders':api.private('OpenOrders').get('open',{}),
            'closed':api.private('ClosedOrders').get('closed',{})}
def order_state(api,txid):
    q=api.private('QueryOrders',{'txid':txid})
    return q.get(txid,{})
