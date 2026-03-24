# Deployment Instructions - GitHub Triage Voice
## Hour 216 - 謀生 (Money-Making) Task

### Quick Deploy: Netlify Drop (Recommended)
**Time**: 2 minutes  
**Cost**: Free  
**URL**: https://app.netlify.com/drop

**Steps:**
1. Go to https://app.netlify.com/drop
2. Drag `products/github-triage-voice/` folder
3. Get live URL instantly (e.g., `github-triage-voice-abc123.netlify.app`)
4. Update links in `hn_post.md`, `reddit_post.md`, `twitter_thread.md`
5. Submit posts with LIVE URL

### Alternative: GitHub Pages
**Time**: 5 minutes  
**Cost**: Free  
**Requirements**: Public repo

**Steps:**
1. Create repo `github-triage-voice`
2. Push `index.html` and assets
3. Enable GitHub Pages in settings
4. Wait 1-2 minutes for deployment
5. URL: `https://USERNAME.github.io/github-triage-voice`

### Alternative: Vercel
**Time**: 3 minutes  
**Cost**: Free tier

```bash
# Using Vercel CLI
npm i -g vercel
cd products/github-triage-voice
vercel --prod
```

### Post-Deploy Checklist
- [ ] Live URL loads correctly
- [ ] Email form works (test submit)
- [ ] Meta tags render in social previews
- [ ] Mobile layout is readable
- [ ] Update all post files with live URL

### Files to Deploy
```
github-triage-voice/
├── index.html          # Main landing page
├── waitlist.csv        # Empty template
├── hn_post.md          # HN post (update URL)
├── reddit_post.md      # Reddit post (update URL)
├── twitter_thread.md   # Twitter thread (update URL)
└── DEPLOY.md           # This file
```

### Validation Metrics
After deployment, track:
| Metric | Target | Source |
|--------|--------|--------|
| Waitlist signups | 20 | Form submissions |
| HN upvotes | 10 | HN front page |
| Page views | 100 | Netlify analytics |

---
Generated: Hour 216, 2026-03-22
紗織 ⭐
