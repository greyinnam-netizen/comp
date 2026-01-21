/**
 * COMP Bookmark Capture Script
 *
 * Paste this into browser console while on twitter.com/i/bookmarks
 * Scroll through your bookmarks, then run: COMP.export()
 */

(function() {
  'use strict';

  // Storage for captured bookmarks
  const captured = new Map();
  let captureCount = 0;

  // Hook into fetch to intercept bookmark API responses
  const originalFetch = window.fetch;
  window.fetch = async function(...args) {
    const response = await originalFetch.apply(this, args);

    // Clone response so we can read it without consuming
    const url = args[0]?.url || args[0];
    if (typeof url === 'string' && url.includes('/Bookmarks')) {
      try {
        const clone = response.clone();
        const data = await clone.json();
        processBookmarkResponse(data);
      } catch (e) {
        // Ignore parse errors
      }
    }

    return response;
  };

  // Process bookmark API response
  function processBookmarkResponse(data) {
    try {
      // Navigate the GraphQL response structure
      const instructions = data?.data?.bookmark_timeline_v2?.timeline?.instructions ||
                          data?.data?.bookmark_timeline?.timeline?.instructions || [];

      for (const instruction of instructions) {
        const entries = instruction?.entries || [];
        for (const entry of entries) {
          const tweet = extractTweet(entry);
          if (tweet && !captured.has(tweet.id)) {
            captured.set(tweet.id, tweet);
            captureCount++;
          }
        }
      }

      console.log(`[COMP] Captured: ${captured.size} bookmarks`);
    } catch (e) {
      console.warn('[COMP] Parse error:', e.message);
    }
  }

  // Extract tweet data from entry
  function extractTweet(entry) {
    try {
      const content = entry?.content?.itemContent?.tweet_results?.result ||
                     entry?.content?.itemContent?.tweet_results?.result?.tweet;

      if (!content) return null;

      const legacy = content?.legacy || content?.tweet?.legacy;
      const user = content?.core?.user_results?.result?.legacy ||
                  content?.tweet?.core?.user_results?.result?.legacy;

      if (!legacy) return null;

      const id = legacy.id_str || content.rest_id;

      return {
        id: id,
        text: legacy.full_text || '',
        author: user?.screen_name || null,
        author_name: user?.name || null,
        author_id: user?.id_str || null,
        created_at: legacy.created_at || null,
        url: `https://twitter.com/${user?.screen_name || 'i'}/status/${id}`,
        retweet_count: legacy.retweet_count || 0,
        favorite_count: legacy.favorite_count || 0,
        media: extractMedia(legacy),
        links: extractLinks(legacy),
        hashtags: extractHashtags(legacy)
      };
    } catch (e) {
      return null;
    }
  }

  // Extract media URLs
  function extractMedia(legacy) {
    const media = legacy?.entities?.media || legacy?.extended_entities?.media || [];
    return media.map(m => m.media_url_https || m.media_url).filter(Boolean);
  }

  // Extract expanded URLs
  function extractLinks(legacy) {
    const urls = legacy?.entities?.urls || [];
    return urls.map(u => u.expanded_url || u.url).filter(Boolean);
  }

  // Extract hashtags
  function extractHashtags(legacy) {
    const tags = legacy?.entities?.hashtags || [];
    return tags.map(t => t.text).filter(Boolean);
  }

  // Export functions
  window.COMP = {
    // Get current count
    count: () => captured.size,

    // View captured data
    view: () => Array.from(captured.values()),

    // Export as JSON and download
    export: function(filename = 'bookmarks.json') {
      const data = {
        extracted_at: new Date().toISOString(),
        source: 'twitter.com/i/bookmarks',
        count: captured.size,
        tweets: Array.from(captured.values())
      };

      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);

      console.log(`[COMP] Exported ${captured.size} bookmarks to ${filename}`);
      return data;
    },

    // Copy to clipboard
    copy: function() {
      const data = {
        extracted_at: new Date().toISOString(),
        source: 'twitter.com/i/bookmarks',
        count: captured.size,
        tweets: Array.from(captured.values())
      };

      navigator.clipboard.writeText(JSON.stringify(data, null, 2));
      console.log(`[COMP] Copied ${captured.size} bookmarks to clipboard`);
    },

    // Reset capture
    reset: function() {
      captured.clear();
      captureCount = 0;
      console.log('[COMP] Reset - ready to capture');
    },

    // Help
    help: function() {
      console.log(`
COMP Bookmark Capture
=====================
Commands:
  COMP.count()   - Show captured count
  COMP.view()    - View captured bookmarks
  COMP.export()  - Download as JSON file
  COMP.copy()    - Copy JSON to clipboard
  COMP.reset()   - Clear and start over
  COMP.help()    - Show this help

Instructions:
  1. Scroll through your bookmarks
  2. Watch the capture count increase
  3. Run COMP.export() when done
      `);
    }
  };

  // Ready message
  console.log(`
========================================
  COMP Bookmark Capture - Ready
========================================
  Scroll through your bookmarks.
  Bookmarks are captured automatically.

  Run COMP.export() when done.
  Run COMP.help() for commands.
========================================
  `);

})();
