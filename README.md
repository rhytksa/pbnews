# Pancreatobiliary Weekly
췌담도학 전문의용 주간 문헌 브리핑. 매주 금요일 07:00 KST PubMed 검색, 한국어 선별 리뷰 별도 갱신.
- ERCP, EUS, 췌장염, IPMN, 담석, 양성 담도질환, 췌장·담도 종양, 약물, 수술, 진단·AI, 기초·중개, 진료지침.
- `data/articles.json`: 자동 수집 원본. DOI/PMID/정규화 제목 중복 제거, 복수 분야 태그.
- `data/reviews.json`: 검증 가능한 원문 기반 선별 리뷰 및 공식 학회 초록. 원본 자료와 독립적으로 유지.
- 리뷰 항목: id, pmid, doi, title, journal, publication_date, category, categories, first_seen, pubmed_url(학회는 공식 원문 URL), doi_url, importance(1–5), review.status(ai_reviewed 또는 reviewed), review.design, population, regimen, results, limitations, clinical_implications, research_idea, evidence_scope.
- AI 분석은 전문가 검토 완료와 구분. 초록만 확인한 경우 명시. 결과 미공개와 미보고를 구분. 새 결과 없는 중복 연구 제외, 후속 분석은 별도 신규 결과일 때만 연결.
- 학회: DDW, UEG Week, ESGE Days, ACG, APDW, IAP, EPC, ASCO GI, ASCO, ESMO 공식 초록 검색은 별도 선별 리뷰 과정에서 수행.
- 중요도 5: 진료 변경 가능성, 4: 주요 임상 연구, 3: 의미 있는 관찰 연구/메타분석, 2: 탐색 연구, 1: 제한적 증례/기초연구. 검색점수는 임상 중요도와 별개.
- Pages: Settings → Pages → Deploy from a branch → main / (root).
- Actions에서 Weekly PubMed collection 수동 실행 가능.
