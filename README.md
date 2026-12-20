# ODS-27 태블릿 화면 작업 폴더

운영 중인 금융권 하이브리드앱의 일부 메뉴를 피그마 시안대로 코딩하기 위한 작업 폴더입니다.
구형 태블릿(iOS 9+, Android 4.4+ WebView) 호환 규칙이 AI에 자동 적용됩니다.

## 폴더 구조

```
ods-27-project/
├── .clinerules                      ← Cline용 AI 규칙 (자동 적용)
├── .github/
│   └── copilot-instructions.md      ← GitHub Copilot용 AI 규칙 (자동 적용)
├── .vscode/
│   └── mcp.json                     ← Figma MCP 연결 설정
├── html/
│   └── ods-27-sample.html           ← 샘플 화면 (구조·동작 확인용)
├── css/
│   └── ods-27-common.css            ← 공통 CSS (래퍼 범위 초기화, 디자인 토큰, 공통 컴포넌트)
├── js/
│   └── ods-27-common.js             ← 공통 JS (ES5, window.ODS27 네임스페이스)
├── images/                          ← 피그마에서 내보낸 이미지
├── specs/
│   └── ods-27-template.md           ← 화면별 설정 양식 (운영 반영 안 함)
└── fonts/                           ← 웹폰트 (WOFF + TTF)
```

`.clinerules`, `.github`처럼 점(.)으로 시작하는 파일은 운영체제에서 숨김 파일로 보일 수 있습니다.
지우지 말고 그대로 두세요.

## 처음 할 일

1. 압축을 풀고 VS Code(또는 vscode.dev)에서 `ods-27-project` 폴더를 엽니다.
   vscode.dev는 Chrome·Edge에서 "Open Folder"로 내 컴퓨터 폴더를 열 수 있습니다.
2. `css/ods-27-common.css` 맨 위의 **디자인 토큰 표**를 피그마 시안의 색상·글꼴·간격 값으로 바꿉니다.
3. `js/ods-27-common.js`의 `ODS27.callNative`에서 `window.NativeBridge`를 운영 앱의 실제 브리지 이름으로 바꿉니다
   (네이티브 연동이 없으면 그대로 둬도 됩니다).
4. `html/ods-27-sample.html`을 브라우저로 열어 탭 전환과 반응형(창 폭 1024 / 800 / 600px)을 확인합니다.

## 피그마 화면을 AI에게 코딩시킬 때

### 준비
- 피그마 Dev Mode(또는 Inspect 패널)에서 화면 폭, 색상, 글꼴, 간격 값을 확인합니다.
- 이미지·아이콘은 PNG(2배수) 또는 SVG로 내보내고, 파일 이름을 `ods-27-`로 시작하게 바꿔 `images/`에 넣습니다.
  예: `ods-27-ico-arrow.png`, `ods-27-img-banner.png`
- 시안 화면 캡처 이미지를 AI 채팅에 첨부하면 정확도가 높아집니다.

### 요청 예시 (그대로 복사해서 수정)

```
첨부한 피그마 화면을 코딩해줘.

- 화면 이름: 계좌 조회 (파일명 접두어: ods-27-account)
- 만들 파일: html/ods-27-account.html, css/ods-27-account.css, js/ods-27-account.js
- 공통 파일 css/ods-27-common.css, js/ods-27-common.js 는 먼저 읽고 재사용해줘.
- 시안 기준 폭: 1024px (태블릿 가로)
- 1023px 이하, 767px 이하에서 바뀌는 점: [예: 3단 카드 → 2단 → 1단]
- 사용할 이미지: images/ods-27-ico-arrow.png
- 동작: [예: 탭 전환, 아코디언 펼침/접힘]

규칙 파일을 지켰는지 마지막에 자가 점검표로 확인해줘.
```

### 결과 검토 (AI가 규칙을 어겼는지 직접 확인)
VS Code에서 `Ctrl+Shift+F`(Mac은 `Cmd+Shift+F`)로 아래 단어를 검색해 결과가 나오면 수정을 요청합니다.

| 파일 | 검색어 |
|---|---|
| CSS | `grid`, `gap`, `clamp(`, `var(--`, `dvh`, `rem`, `sticky` |
| JS | `let `, `const `, `=>`, `` ` ``(백틱), `Promise`, `fetch(`, `.forEach(`, `.includes(`, `.closest(`, `classList` |
| HTML | `style=`, `onclick=` |

## Figma MCP로 코딩시키기

1. VS Code **데스크톱 앱**에서 이 폴더를 엽니다 (GitHub Copilot 로그인 필요).
2. `.vscode/mcp.json`을 열고 `figma` 위의 **Start** → **Allow access** → 피그마 계정으로 로그인합니다.
3. Copilot Chat을 **Agent** 모드로 바꾸고, 도구 목록에 Figma 도구가 켜져 있는지 확인합니다.
4. 피그마에서 코딩할 프레임을 선택 → 우클릭 → **Copy/Paste as → Copy link to selection**.
5. 아래 요청문에 링크를 붙여 보냅니다.

```
이 피그마 프레임을 코딩해줘: [프레임 링크]

- 화면 이름/접두어: ods-27-account
- 만들 파일: html/ods-27-account.html, css/ods-27-account.css, js/ods-27-account.js
- 먼저 css/ods-27-common.css, js/ods-27-common.js 를 읽고 재사용해줘.
- Figma MCP가 주는 React/Tailwind 코드는 참고만 하고, 규칙 파일대로 순수 HTML/CSS/ES5로 다시 작성해줘.
- 피그마 변수 값은 common.css 디자인 토큰 표에 실제 값으로 추가해줘.
- 이미지는 images/ 에 ods-27- 이름으로 저장해줘.
- 1023px / 767px 분기: [예: 3단 카드 → 2단 → 1단]
- 마지막에 규칙 파일의 자가 점검표로 확인해줘.
```

6. 결과를 브라우저에서 시안과 나란히 놓고 비교한 뒤, 다른 부분을 구체적으로 지적해 수정시킵니다.
   (예: "카드 제목이 시안은 20px Bold인데 18px로 되어 있어")

## 화면마다 설정이 다를 때

규칙은 두 등급입니다.
- **[A] 절대 규칙**: 구형 기기 호환, `ods-27` 접두어, ES5, 웹표준·접근성 → 어떤 화면에서도 바꿀 수 없습니다.
- **[B] 기본값**: 색상·크기, 분기점별 변화 방식, 테이블 세부 → 화면별로 바꿀 수 있습니다.

바꾸는 방법:
1. `specs/ods-27-template.md`를 복사해 `specs/ods-27-account.md`처럼 저장하고, 기본값과 다른 부분만 채웁니다.
2. 요청할 때 "specs/ods-27-account.md 설정대로 만들어줘"라고 함께 적습니다.
3. 간단한 차이는 설정 파일 없이 요청문에 바로 적어도 됩니다.

시안이 [A] 규칙과 부딪히면 AI가 코드를 쓰기 전에 대안을 제시하고 선택을 묻습니다. 고른 대안은 그 화면의 specs 파일에 기록됩니다.
규칙 자체가 업무와 맞지 않으면 `.clinerules`와 `.github/copilot-instructions.md`를 직접 고치면 됩니다 (두 파일을 똑같이 유지하세요).

## 운영 앱에 반영할 때

- 각 파일을 앱의 기존 폴더(css, js, images 등)에 **복사만** 합니다. `specs/`, `.clinerules`, `.github`, `.vscode`는 반영하지 않습니다. 기존 파일은 덮어쓰지 않습니다.
  모든 파일이 `ods-27-`로 시작하므로 이름이 겹치지 않습니다.
- 앱 폴더 구조가 이 작업 폴더와 다르면 HTML의 `../css/`, `../js/`, 이미지 경로를 앱 경로에 맞게 고칩니다.
- 기존 페이지에 화면 일부만 넣는 경우:
  - `<div class="ods-27-wrap">` ~ `</div>` 부분만 옮깁니다 (`<head>`, meta 태그는 옮기지 않음).
  - CSS·JS 파일 연결(`<link>`, `<script>`)을 해당 페이지에 추가합니다.
- 반영 후 실제 구형 기기(또는 에뮬레이터)에서 꼭 확인합니다.

## 지원 대상

- iOS 9 이상 Safari / WKWebView
- Android 4.4 이상 WebView
- 최신 Chrome, Safari, Edge, Samsung Internet
