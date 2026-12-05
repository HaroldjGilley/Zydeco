# How We Say Goodbye: production system

A faceless documentary channel (@HowWeSayGoodbye) about funeral traditions and remembrance around
the world. Each episode: one place, one custom, one framed question, real history, original
paper-diorama illustrations, a calm narrator, and a closing question to viewers.

## Publishing schedule (US Central time)

| Day | What goes out |
|---|---|
| Thursday 10:00 | Long film (6 to 12 min) |
| Saturday 10:00 | Short cut from that week's film, linked to it as the related video |
| Tuesday 10:00 | Second Short (a different moment from the same film, or a standalone fact) |

Production runs a week ahead: films are rendered and uploaded as **scheduled** (private until their
publish time), so a failed render never causes a missed slot.

## Weekly loop (automated)

1. **Monday:** pick the next topic from `backlog.md`, research it from reputable sources (museums,
   universities, national heritage bodies, encyclopedias), and write `episodes/<id>/episode.json`
   and `metadata.json` (see Episode 1 for the format).
2. **Editorial check** (`checklist.md`): facts sourced, no em dashes, respectful, non-graphic, no
   real person depicted or imitated, nothing about recent tragedies, AI use stated in the description.
3. **Render:** `python3 pipeline/make_episode.py episodes/<id>` makes the narration, stills,
   thumbnails, the 16:9 film with captions (`.srt`) and the 9:16 Short. Music: two instrumental
   tracks from vidIQ (25 credits each) saved as `music/dirge.mp3`-style files named in the episode.
4. **Upload:** the finished files go to Drive (`How We Say Goodbye/Episodes/<id>`) and are uploaded to
   YouTube through vidIQ as scheduled videos with title, description, tags, captions and thumbnail.
5. **Review:** 7 and 28 days after release, pull analytics (views, retention, click-through) and
   adjust titles, thumbnails and the backlog.

## YouTube rules this channel follows

- **Original, not mass-produced** (inauthentic content policy, July 2025): every film has its own
  research, script, structure and artwork. No templated reuploads, no recycled scripts, no
  slideshows of stock clips. Shorts are cut from our own films.
- **AI disclosure:** every description says the scenes, narration and music are AI-made
  dramatizations. The altered-or-synthetic toggle is set to "No" because the art is clearly
  illustrated and the voice is a generic narrator, not a copy of a real person; it is set to "Yes"
  for any photoreal scene or real person.
- **Sensitive subject:** grief is treated with care. No graphic imagery of bodies, no recent deaths,
  no named private individuals, no medical or legal advice.
- **Not made for kids**, category Education (27).
- **Shorts:** vertical 9:16, under 60 seconds, captions burned in, linked to the full film.
- **Music:** only royalty-free tracks generated for us, so no Content ID claims.

## Monetization path

| Stage | Requirement (verify on YouTube's own page before applying) |
|---|---|
| Fan funding (memberships, Super Thanks) | 500 subscribers + 3,000 watch hours (12 mo) or 3M Shorts views (90 days) |
| Ads, until Jan 31, 2027 | 1,000 subscribers + 4,000 watch hours or 10M Shorts views |
| Ads, new applicants from Feb 1, 2027 (reported) | 1,000 subscribers + 8,000 watch hours or 20M Shorts views |

Applying needs the channel owner: 2-step verification on the Google account, an AdSense account
and tax details. Those are done once, by the owner, when the channel qualifies.

## What needs the owner (only these)

1. **Once now:** connect the channel to vidIQ (one Google sign-in) so uploads can be scheduled.
2. **Once, at eligibility:** apply to the Partner Program (AdSense and tax details).

## Costs per episode (estimate)

- Images: about 40 stills plus 2 thumbnails with OpenAI image generation, roughly $5 to $10.
- Narration: OpenAI text to speech, under $1.
- Music: 2 vidIQ tracks, 50 credits (the plan includes 2,000 a month).
