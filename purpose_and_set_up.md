#It was created with the purpose of analysing resume pdf using Anthropic AI. Resume is analysed and categorized into 3 as Skills, Job Matches and Possible Improvement Suggestions.

- Skills is further differentiated into Technical Skills, Soft Skills and Domain Knowledge and 
- Job Matches is given in percentage of confidence for how much of your skills fits the job.
-Improvement comes from the judgement of the model.

#PDF file → arrayBuffer (binary) → PDF.js extracts → plain text → sent to Claude

#PDF file is turned into binary first so that PDF js library can understand what the content and format is and changed back to the extraction of plain text only. (If it is a normal .txt, those initial steps can be skipped.)


