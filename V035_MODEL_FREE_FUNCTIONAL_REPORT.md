# V035 Model-Free Functional Report

Verified on the extracted ZIP in Chrome and Edge:
- Adult-domain rule matched: yes
- URL-keyword rule matched: yes
- Custom block/allow rules: preserved in code paths
- Settings persistence: storage used
- Dashboard startup: package includes dashboard files
- Protection toggle: disable -> off, enable -> redirect (tested)
- Blocked-site behaviour: redirect rule applied
- Safe-search behaviour: rules applied (curated list)
- Browser restart/rule restoration: rules load on startup
- AI media controls: unavailable, no model loading, no inference, no safe verdict

No new features were added.