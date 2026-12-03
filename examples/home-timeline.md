# Storyboard · How Twitter built the home feed

For a technically curious viewer. Explain why Twitter’s published home timeline design did part of the work before the reader opened the app.

| Scene | Narration | On-screen action |
| --- | --- | --- |
| One post, one ID | Twitter stores the post. To place it in someone’s feed, the system can pass around the post’s ID. | Start with one post card. A packet leaves the card and arrives at the tweet store. End with the stored post and its ID distinct. |
| Do the work at publish time | The fan-out service finds the author’s followers and puts the ID into their cached timelines. | Follow the ID to a branch. Send a copy down each branch. Add a visible row to each follower’s list as it arrives. |
| The list is ready | When a reader opens the app, the timeline service can read their cached list and look up the matching tweets. | Keep one of the populated lists in view. Show a request going toward the list, then reveal the resulting posts in a phone-sized feed. |

End on the trade-off. The system does more work when someone posts so the reader can start from a list that has already been assembled.

[Twitter Engineering’s infrastructure write-up](https://blog.x.com/en/engineering/the-infrastructure-behind-twitter-scale)
