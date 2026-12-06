# PB Oncology Weekly
췌장암·담도암 항암치료 최신 연구 브리핑. 매주 금요일 오전 7시(Asia/Seoul) PubMed 문헌 자동 수집, DOI/PMID 중복 제거, 날짜별 아카이브 제공.

## 운영 구조
- `index.html`: 한국어 연구 브리핑 및 검색 UI
- `data/articles.json`: 수집된 문헌의 영구 기록
- `scripts/update.py`: PubMed API 검색/메타데이터 추출/중복 제거
- `.github/workflows/weekly.yml`: 금요일 예약 실행 및 변경 커밋

**중요**: PubMed에서 확인된 서지정보·초록은 자동 수집하지만, HR/95% CI/RDI 수치와 임상적 결론을 AI가 추론하여 만들어 넣지 않습니다. 연구 설계/결과/한계/시사점은 `data/articles.json`의 `review` 필드에 사람이 확인하여 기록할 수 있으며 '검토 완료' 상태일 때만 검토된 분석으로 표시됩니다. 학회 초록은 PubMed 수록분부터 수집하며 전체 학회 웹사이트를 자동 검색하는 기능은 별도 연동이 필요합니다.

## Pages
Settings → Pages → Build and deployment → Deploy from a branch → main / (root) → Save.

## 첫 실행
Actions → Weekly PubMed collection → Run workflow. 자동 실행은 매주 금요일 07:00 한국시간에 예약되어 있으나 GitHub 측 사정에 따라 지연될 수 있습니다. Actions 활성화 및 저장소 권한 설정이 필요합니다.
