export default {
  async fetch(request) {
    const url = new URL(request.url);
    // Örnek: ?handle=@KozaTv veya ?id=VIDEO_ID
    const handle = url.searchParams.get("handle") || "@KozaTv";
    const videoId = url.searchParams.get("id");
    
    const targetUrl = videoId 
      ? `https://youtube.com{videoId}`
      : `https://youtube.com{handle}/live`;

    try {
      const response = await fetch(targetUrl, {
        headers: {
          "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
          "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7"
        }
      });

      const html = await response.text();
      const match = html.match(/"hlsManifestUrl":"([^"]+)"/);

      if (!match || !match[1]) {
        return new Response("Canli yayin bulunamadi. Kanal su an yayinda olmayabilir.", { status: 404 });
      }

      const m3u8Url = match[1].replace(/\\u0026/g, "&");
      
      // YouTube IP kilidini asmak icin m3u8 icerigini Cloudflare uzerinden cekip oynaticiya ver
      const m3u8Res = await fetch(m3u8Url, {
        headers: {
          "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
        }
      });
      
      const m3u8Text = await m3u8Res.text();

      return new Response(m3u8Text, {
        status: 200,
        headers: {
          "Content-Type": "application/vnd.apple.mpegurl",
          "Access-Control-Allow-Origin": "*",
          "Cache-Control": "no-cache"
        }
      });

    } catch (err) {
      return new Response("Hata: " + err.message, { status: 500 });
    }
  }
};
