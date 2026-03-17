I never actually intended to publish this, even organizing it a little bit felt kinda gross lol

But it's here now. hooray!


The rough workflow
------------------

ng4_review_match.py pulls the initial dataset from the Steam Reviews API.

It should create:

- ng4_all_dlc_reviews_crossmatched_with_base.csv
- ng4_negative_dlc_reviewers_crossmatched.csv
- ng4_negative_dlc_summary_stats.csv
- ng4_positive_base_negative_dlc_users.csv


That first CSV (ng4_all_dlc_reviews_crossmatched_with_base.csv) is basically the foundation dataset.

It contains:

- DLC reviews
- base game reviews
- reviewer steamID
- playtime metadata
- some review stats


After that I ran ng4_review_analysis.py which just does some very basic text exploration:

- word frequency
- common phrases
- bigram patterns

This was mostly just me trying to sanity check what people were actually saying in reviews.

Data source
-----------

Steam Reviews API  
https://store.steampowered.com/appreviews/

Data sets not included with repo (didn't want to upload everyones steamID's and reviews). 

Order of Operations
-----------
```
ng4_review_match.py
ng4_review_analysis.py
ng4_achievement_check.py
ng4_achievement_analysis_v2.py
ng4_content_complaint_analysis_v2.py
ng4_positive_vs_negative_engagement.py
```

Achievements / engagement
-------------------------

Next step was trying to answer the question:

"Did the people complaining about lack of content actually play the optional content?"

For that I wrote ng4_achievement_check.py.

This script goes through each steamid and checks their public achievement page:

https://steamcommunity.com/profiles/{steamid}/stats/2627260/achievements

Achievements use the **base game app id** because Steam ties achievements and playtime to the base game, not the DLC app id.

The script looks for the achievement names directly in the page text and then merges them into the dataset.

That produces:

ng4_reviewers_achievement_status.csv


Downstream analysis scripts
---------------------------

Everything after that just reads:

ng4_reviewers_achievement_status.csv


Theres a schema issue with ng4_achievement_analysis.py but I left it in there because I couldn't remember what I was doing with the v1. I think I ended up not using it once I rewrote v2 to align with the ach_* columns but maybe I'm forgetting.


These scripts slice the dataset in different ways (I kept coming up with questions as I went):

- ng4_achievement_analysis.py
- ng4_achievement_analysis_v2.py
- ng4_content_complaint_analysis.py
- ng4_content_complaint_analysis_v2.py
- ng4_positive_engagement_analysis.py
- ng4_positive_vs_negative_engagement.py
- ng4_profile_visibility_estimate.py


The v1 / v2 scripts aren't strictly really improvements so much as my own laziness manifested into wanting to make changes without using git because my dev environment wasn't set up. It was a lazy weekend project but I feel its probably worth reiterating because its bad, man. Its bad. lol

anywho the workflow for creating and using v2 was mostly:

copy script  
paste script  
tweak it  
run it again  

repeat until something useful fell out, hence the repetition.


Limitations
-----------

Some obvious caveats:

- achievement visibility depends on public Steam profiles
- no visible achievements does not mean someone didn't play the content without validating the inaccessible profile.
- complaint detection is keyword based, not fancy NLP
pipeline:
- review scrape  
- crossmatch reviewers  
- scrape achievement visibility  
- analyze engagement vs review sentiment

Lastly, this originally lived in one giant folder — scripts and datasets all mixed together. I split things into folders here and updated the file paths, but candidly I didn't re-run the full pipeline after doing that. Even though it wasn't that long ago, this project is like a lifetime ago -  trying to remember what order I ran the scripts in was difficult lol

So if something doesn't run smoothly, Sorry about that :\

Thank you though! Fingers crossed it's still working. Should be but I already didn't intend to return to this to even this degree. I'm going to bed!

Good night!

