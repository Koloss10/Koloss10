const VENUES=[
  ['binance','Binance'],['bybit','Bybit'],['okx','OKX'],['bitget','Bitget'],['gate','Gate']
];
const MARKETS=['spot','futures','futuresSpot'];

// Baseline QA rules only. These are normalized placeholders until each venue's
// official instrument metadata is fetched in the dedicated adapter/testnet stage.
const BASE={
  spot:{qtyStep:0.0001,minQty:0.0001,minNotional:5,maxOrderQty:100000,maxOrders:20,priceTick:0.01,maxMarketNotional:100000,wholeCoin:false,contractMultiplier:1},
  futures:{qtyStep:0.001,minQty:0.001,minNotional:5,maxOrderQty:10000,maxOrders:20,priceTick:0.01,maxMarketNotional:100000,wholeCoin:false,contractMultiplier:1},
  futuresSpot:{qtyStep:0.001,minQty:0.001,minNotional:5,maxOrderQty:10000,maxOrders:20,priceTick:0.01,maxMarketNotional:100000,wholeCoin:false,contractMultiplier:1}
};

export const ADAPTERS=VENUES.map(([id,name])=>({
  id,name,status:'fixture',privateTrading:'blocked',withdrawals:false,transfers:false,
  markets:Object.fromEntries(MARKETS.map(m=>[m,{...BASE[m]}]))
}));

export function adapterCatalog(){
  return {schema:'csp.adapters.v1',version:'v58',liveTrading:false,withdrawals:false,transfers:false,venues:ADAPTERS};
}
export function adapterRule(venue,market,symbol=''){
  const a=ADAPTERS.find(x=>x.id===String(venue||'').toLowerCase());
  const r=a?.markets?.[market]||BASE[market]||BASE.futures;
  return {...r,venue:a?.name||venue,symbol:String(symbol||'').toUpperCase(),market,source:'fixture'};
}
export function adapterHealth({labMetrics={},botConnections={}}={}){
  return ADAPTERS.map(a=>{
    const c=(botConnections.venues||[]).find(x=>x.id===a.id)||{};
    return {id:a.id,name:a.name,adapter:'fixture',status:'READY_FOR_TESTNET',apiConfigured:Boolean(c.keyConfigured&&c.secretConfigured),tradePermission:false,withdrawPermission:false,transferPermission:false,source:'normalized-rules'};
  });
}
