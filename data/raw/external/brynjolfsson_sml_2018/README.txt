Suitability for Machine Learning (SML), Brynjolfsson, Mitchell and Rock (2018),
"What Can Machines Learn, and What Does It Mean for Occupations and the Economy?",
AEA Papers and Proceedings 108: 43-47. https://doi.org/10.1257/pandp.20181019

File: autoScores.csv (downloaded 14 November 2026, unmodified; MIT License, Copyright (c) 2024 OpenAI)

Source: public replication repository of Eloundou, Manning, Mishkin and Rock (2024),
"GPTs are GPTs", Science. https://github.com/openai/GPTs-are-GPTs
Raw URL (pinned to the tree at commit 0471612fef3cc22b74fb884d27bff9dbd3770582):
https://raw.githubusercontent.com/openai/GPTs-are-GPTs/0471612fef3cc22b74fb884d27bff9dbd3770582/data/autoScores.csv
Git blob SHA-1 2d519acda0c9ceeafacdce373ee6364da4739324 (matches the GitHub tree); 4,915,539 bytes.
full_labelset.tsv (data/raw/external/) comes from the same repository.

Contents: 737 detailed SOC 2010 codes (column simpleOcc) x 9 years (2011-2019), with
occupation-level measures that Eloundou et al. merged from other papers. The SML column is mSML,
labelled "Suitability for Machine Learning" in their code/norm_otherscore_statsregs.do. It is
constant across years within an occupation. The file also carries Webb's pct_software, pct_robot
and pct_ai, a felten_raj_seamans column, Frey-Osborne and routine measures; we use only mSML.
