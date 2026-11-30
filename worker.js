// Cloudflare Worker starter: API shim for future live match provider.
// Configure secrets with: wrangler secret put PROVIDER_API_KEY
export default { async fetch(request, env) {
 const url=new URL(request.url);
 if(url.pathname==='/api/health') return Response.json({ok:true,service:'ETH Scout API'});
 if(url.pathname==='/api/provider-status') return Response.json({connected:!!env.PROVIDER_API_KEY, note:'Wire a licensed Ethiopian league data provider here.'});
 return new Response('ETH Scout API',{headers:{'content-type':'text/plain'}});
}};
