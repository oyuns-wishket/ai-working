---
name: fde-task-screening
description: FDE 지원자의 사전 과제·과제 답안을 등록된 채용원칙과 JD 기준으로 스크리닝한다. 과제 스크리닝, 사전 과제 평가, fde-task-screening 요청에 사용한다. 이력서만 검토하는 요청은 fde-screening을 사용한다.
---

# FDE 과제 스크리닝

[공통 실행 절차](../fde-screening/SKILL.md)를 읽고 그대로 적용하되, adapter의 종류 인자만 `resume` 대신 **`task`**로 쓴다. adapter는 같은 정본의 `../fde-screening/scripts/screening.py`다.

예: `python3 "<adapter>" task plan "<지원자 폴더>"`, `task start`, `task next`, `task step`, `task context`, `task record`, `task finish`.

과제 번들이 제공하는 단계·문항·채용원칙·점수 기준·리포트가 정본이다. 서류 번들의 단계나 기준으로 대체하지 않는다. 받은 단계 안내를 모두 수행하며 호출 기록 없이 평가하거나 판정하지 않는다. 여러 명의 답안은 지원자별로 분리하고 최종 채용 결정은 사람이 한다.
