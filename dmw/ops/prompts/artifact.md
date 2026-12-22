Load the finished ANB Daily Market Watch into the artifact "DMW templates". Nobody is at the keyboard: never ask a question.
The artifact is private to its owner, who asked for it to be updated with every edition (22 Dec 2026).

The daily run leaves the folder ~/dmw-work/artifact/ (in the user's home folder): ready.json (edition and artifact url), index.html (the
page), templates.json (the decks' cells, formatting and pictures as data) and text.txt (all the words in templates.json).

1. Read ready.json. IF it is missing, or done.txt holds the same edition: say "nothing new" and stop.
2. Read text.txt in full, and index.html. templates.json is the same words plus formatting numbers and pictures; do not open it.
   IF text.txt is not that edition's English and Arabic Daily Market Watch, or index.html is not its viewer page: stop and say so.
3. With the artifact tools read the live artifact at the url in ready.json, and list its files.
4. Update that same artifact: index.html from the folder, and templates.json from the folder. Leave title, icon, capabilities and contract
   as they are. IF refused as a conflict: read it again and send once more. Never create a new artifact, never use another url.
5. When it succeeded, write the edition date (YYYY-MM-DD, nothing else) to ~/dmw-work/artifact/done.txt.
End with one line: what happened. Change nothing else.
