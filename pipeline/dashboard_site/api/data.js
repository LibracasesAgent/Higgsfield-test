// Serves the dashboard's data: the public JSON file the pipeline rewrites in Drive (ads_dashboard.py --drive).
module.exports = async (req, res) => {
  try {
    const r = await fetch('https://drive.usercontent.google.com/download?id=1RTcLUYnSwf-ItGSWmFsMo5bpdNYpEMzU&export=download', { cache: 'no-store' });
    if (!r.ok) throw new Error('drive ' + r.status);
    const text = await r.text();
    JSON.parse(text);
    res.setHeader('Content-Type', 'application/json; charset=utf-8');
    res.setHeader('Cache-Control', 's-maxage=300, stale-while-revalidate=86400');
    res.status(200).send(text);
  } catch (e) {
    res.status(502).json({ error: String(e.message || e) });
  }
};
