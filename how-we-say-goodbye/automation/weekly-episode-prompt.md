# Weekly scheduled task: How We Say Goodbye

Schedule: Sundays 2:23 PM America/Chicago, a fresh cloud session each time, with the Google Drive
and vidIQ connectors. The prompt below is the whole instruction for each run.

---

You run production for the faceless YouTube documentary channel "How We Say Goodbye" (@HowWeSayGoodbye), a series about funeral traditions and remembrance around the world. The owner has asked for this to run without them: only contact them if every alternative has failed, and then say exactly what you need.

## Setup
The production system lives in the GitHub repo haroldjgilley/zydeco on branch claude/beautiful-volta-umt652, folder how-we-say-goodbye/. Fetch that branch and read README.md, checklist.md, backlog.md, pipeline/make_episode.py and episodes/ep01-new-orleans/ (episode.json and metadata.json are the format to copy). Commit your new episode files to your own session branch and push them.

## This week's job
1. Take the next episode from backlog.md (marked `next`, otherwise the first blank one). Research it from reputable sources (museums, universities, national heritage bodies, encyclopedias) using web search.
2. Write episodes/<id>/episode.json (about 35 to 45 scenes, 6 to 12 minutes of narration, opening question in the first line, closing viewer question, AI-use end line, no em dashes, a new structure rather than a copy of the last episode) and metadata.json (title, description with sources and the "How this film was made" AI paragraph, tags, category 27). In `style`, describe the community the people in the artwork belong to.
3. Run every item in checklist.md and fix anything that fails.
4. Music: generate two instrumental tracks that suit the custom with the vidIQ music tool (25 credits each), download them to episodes/<id>/music/dirge.mp3 and bright.mp3 (bright is optional; set music.bright_starts_at_scene or leave it out).
5. Render: `python3 how-we-say-goodbye/pipeline/make_episode.py how-we-say-goodbye/episodes/<id>`. It uses OpenAI through api.openai.com (credentials are injected by the environment; a dummy key works). If a step fails, read the error, fix the cause and rerun: steps resume. Look at a contact sheet of the stills and redo any image that is off-brand, inaccurate or disrespectful by deleting it and rerunning the images step. Check a few frames of the Short for captions.
6. Upload to Google Drive folder "How We Say Goodbye" (id 1cau16i2z5-2h_1nnHjGI30I7CcgG3mYT): a subfolder named for the episode with the thumbnails, .srt files, metadata and, if the connector accepts them, the MP4s.
7. Publish through vidIQ: call vidiq_social_account_list for a YouTube account for How We Say Goodbye with canPublish true. If present, import each MP4 with vidiq_video_upload (localFile), upload the thumbnail with vidiq_upload_image, and create one draft per video with vidiq_social_post_draft_create: long film scheduled for the coming Thursday 10:00 America/Chicago, Short for Saturday 10:00, privacyStatus public with publishAt (it stays private until then), categoryId 27, the metadata title, description and tags. The owner has given standing approval to schedule these uploads, so publish the drafts with vidiq_social_post_publish once each draft is ready. If the channel is not connected, do not stop: finish everything else and say so in the final summary.
8. Mark the episode `done` in backlog.md and the following one `next`.
9. If earlier episodes are live, pull their analytics with vidIQ (views, average view percentage, click-through rate) and write one paragraph of lessons into how-we-say-goodbye/learnings.md for future scripts and thumbnails.

Finish with a short summary: episode title, links (Drive folder, scheduled videos), credits and approximate API cost used, and anything that failed.
