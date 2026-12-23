// Serves the dashboard's data: the public JSON file the pipeline rewrites in Drive (ads_dashboard.py --drive).
// The live site's api/data.js, unchanged except for the module syntax (this project's package.json is "type": "module").
export default async function handler(req, res) {
  try {
    const r = await fetch('https://drive.usercontent.google.com/download?id=1RTcLUYnSwf-ItGSWmFsMo5bpdNYpEMzU&export=download', { cache: 'no-store' });
    if (!r.ok) throw new Error('drive ' + r.status);
    const text = await r.text();
    JSON.parse(text);
    res.statusCode = 200;
    res.setHeader('Content-Type', 'application/json; charset=utf-8');
    res.setHeader('Cache-Control', 's-maxage=300, stale-while-revalidate=86400');
    res.end(text);
  } catch (e) {
    res.statusCode = 502;
    res.setHeader('Content-Type', 'application/json; charset=utf-8');
    res.end(JSON.stringify({ error: String(e.message || e) }));
  }
}
