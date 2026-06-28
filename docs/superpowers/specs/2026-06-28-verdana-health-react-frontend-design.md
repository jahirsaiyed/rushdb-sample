# Verdana Health React Frontend — Design Spec

## Overview

A customer-facing React chat application for the existing Customer Support Agent backend. Styled with an adapted version of the Verdana Health design system — keeping its structural foundations (spacing, elevation, radius, component patterns) while adjusting the visual skin for an e-commerce support context.

## Tech Stack

- **Vite** + **React 18** + **TypeScript**
- **Tailwind CSS v4** with custom design tokens
- **react-router-dom v7** for routing
- No component library — thin custom component layer

## Design Tokens (Adapted from Verdana Health)

### Colors

| Token | Value | Usage |
|-------|-------|-------|
| Primary Navy | #0F172A | Headers, primary actions, trust |
| Secondary Slate | #64748B | Secondary text, borders |
| Accent Teal | #0D9488 | Interactive elements, links, CTAs (replaces sage green) |
| Background | #F8FAFC | Page background |
| Surface | #FFFFFF | Card backgrounds |
| Success | #22C55E | Confirmed, resolved |
| Warning | #EAB308 | Pending, caution |
| Error | #EF4444 | Failed, critical |
| Info | #0EA5E9 | Informational |

### Typography

| Scale | Font | Size | Weight | Line Height |
|-------|------|------|--------|-------------|
| Display | Plus Jakarta Sans | 40px | Bold | 1.15 |
| H1 | Plus Jakarta Sans | 32px | Bold | 1.2 |
| H2 | Plus Jakarta Sans | 24px | Semibold | 1.25 |
| H3 | Plus Jakarta Sans | 20px | Semibold | 1.3 |
| H4 | Plus Jakarta Sans | 16px | Medium | 1.35 |
| Body LG | DM Sans | 18px | Regular | 1.6 |
| Body | DM Sans | 16px | Regular | 1.6 |
| Body SM | DM Sans | 14px | Regular | 1.5 |
| Caption | DM Sans | 12px | Medium | 1.4 |
| Code | Fira Code | 14px | Regular | 1.6 |

### Spacing (8px base)

xs: 4px, sm: 8px, md: 16px, lg: 24px, xl: 32px, 2xl: 48px, 3xl: 64px

### Border Radius

sm: 4px, DEFAULT: 8px, md: 12px, lg: 16px, full: 9999px

### Elevation

- sm: 1px offset, 3px blur, #0F172A at 3%
- DEFAULT: 2px offset, 6px blur, #0F172A at 5%
- md: 4px offset, 16px blur, #0F172A at 7%
- lg: 8px offset, 32px blur, #0F172A at 10%

## Component Layer

Minimal set of reusable components — only what the app needs.

| Component | Variants | Notes |
|-----------|----------|-------|
| Button | Primary, Secondary, Ghost, Destructive | sm/md/lg sizes, disabled state at 0.4 opacity |
| Input | Default, Hover, Focus, Error, Disabled | 42px height, label + helper/error text |
| Card | Default (bordered), Elevated (shadow) | 24px padding, 8px radius |
| Chip | Filter, Filter Active, Status (success/warning/error) | Uppercase, 0.5px tracking, 4px radius |
| Avatar | Image, Initials fallback | Full radius, configurable size |
| MessageBubble | Customer (right, teal accent), Agent (left, navy accent) | Timestamp below clusters |
| Tooltip | Single variant | Navy bg, light text, 8px radius, 240px max width |
| Spinner | Single variant | Loading indicator |

## App Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── ui/           # Button, Input, Card, Chip, Avatar, Tooltip, Spinner
│   │   └── chat/         # MessageBubble, ChatInput, TypingIndicator, FeedbackCard
│   ├── hooks/
│   │   ├── useWebSocket.ts
│   │   ├── useAuth.ts
│   │   └── useConversations.ts
│   ├── lib/
│   │   ├── api.ts        # REST API client
│   │   ├── auth.ts       # Token storage/management
│   │   └── constants.ts
│   ├── pages/
│   │   ├── Login.tsx     # Customer ID input -> dev token
│   │   ├── Chat.tsx      # Main chat view
│   │   ├── History.tsx   # Past conversations list
│   │   └── Profile.tsx   # Customer memory profile
│   ├── styles/
│   │   └── index.css     # Tailwind directives + font imports
│   ├── App.tsx           # Router + auth guard
│   └── main.tsx
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.ts
```

## Routing

| Path | Page | Auth Required |
|------|------|---------------|
| `/login` | Login | No |
| `/` | Chat (new conversation) | Yes |
| `/history` | Conversation list | Yes |
| `/history/:id` | Past conversation (read-only) | Yes |
| `/profile` | Customer memory profile | Yes |

Unauthenticated users redirect to `/login`. After login, redirect to `/`.

## Layout

- **Sidebar** (left): Navigation links (Chat, History, Profile) + active conversation info + logout
- **Main area** (right): Active page content
- **Mobile**: Sidebar collapses into hamburger menu

## Pages

### Login

- Simple form: Customer ID text input + "Sign In" button
- Calls `POST /api/v1/dev/token?customer_id={id}` to get JWT
- Stores token in localStorage
- Redirects to `/` on success

### Chat

- **Top bar**: Conversation title + agent status indicator + end conversation button
- **Message area**: Scrollable, auto-scrolls to bottom. Agent messages left-aligned (navy), customer messages right-aligned (teal). Timestamps below message clusters.
- **Typing indicator**: Animated dots when agent is processing
- **Input area**: Multi-line text input + send button. Enter to send, Shift+Enter for newline.
- **CSAT feedback**: After conversation resolved, a card slides up with 1-5 star rating + optional comment. Calls `POST /conversations/{id}/feedback`.

### History

- Card list of past conversations
- Each card shows: date, first message preview, status chip (active/resolved)
- Click to view full transcript (read-only)

### Profile

- Displays customer memory from `GET /customers/{id}/memory`
- Cards for: trust score, preferences, sentiment trend, interaction history
- Read-only, uses Chip components for tags/statuses

## Real-Time Communication

### WebSocket (Primary)

1. Connect to `ws://localhost:8000/api/v1/ws/{customer_id}` on chat page mount
2. Send messages via WS
3. Receive streamed agent responses
4. Typing indicator shown while waiting for response

### REST Fallback

1. On WS disconnect, switch to `POST /api/v1/conversations/{id}/messages`
2. Display response when POST returns
3. Attempt WS reconnect with exponential backoff (1s, 2s, 4s, 8s, max 30s)

### Connection State

- Connected: green dot in top bar
- Reconnecting: yellow dot + "Reconnecting..." text
- Disconnected (REST fallback): orange dot + "Limited connectivity" text

## Error Handling

| Scenario | Behavior |
|----------|----------|
| Connection lost | Banner at top: "Connection lost. Retrying..." + auto-reconnect |
| API error | Toast notification (bottom-right), auto-dismiss 5s |
| Empty conversations | Friendly text: "No conversations yet. Start one!" |
| Empty profile | Friendly text: "No memory profile available." |
| Loading states | Skeleton cards for history/profile, spinner for chat connect |
| Token expiry | Redirect to `/login` with "Session expired" message |
| Long messages | Word-wrap, code blocks in Fira Code with subtle background |
| Message send failure | Retry button on the failed message bubble |

## API Integration

### Backend Endpoints Used

| Endpoint | Page | Purpose |
|----------|------|---------|
| `POST /api/v1/dev/token` | Login | Get JWT |
| `POST /api/v1/conversations/` | Chat | Start conversation |
| `POST /api/v1/conversations/{id}/messages` | Chat | Send message (REST fallback) |
| `GET /api/v1/conversations/{id}` | Chat, History | Get conversation |
| `POST /api/v1/conversations/{id}/feedback` | Chat | Submit CSAT |
| `GET /api/v1/customers/{id}/memory` | Profile | Get memory profile |
| `WS /api/v1/ws/{customer_id}` | Chat | Real-time chat |

All REST calls include `Authorization: Bearer {token}` header.

## Out of Scope

- Dark mode
- i18n / localization
- Offline-first / service workers
- Push notifications
- File upload in chat
- Admin dashboard
- User registration
