# Smart Invoice POC - Frontend

Next.js frontend application for the Smart Invoice POC.

## Features

- Upload invoice images (PNG, JPG) or PDFs
- View extracted invoice data
- Ask natural language questions about invoices
- Real-time processing status

## Prerequisites

- Node.js 18+
- npm or yarn

## Setup

1. **Install dependencies:**
   ```bash
   npm install
   ```

2. **Run development server:**
   ```bash
   npm run dev
   ```

3. **Open in browser:**
   Navigate to http://localhost:3000

## Configuration

The frontend connects to the AI service at `http://localhost:8000` by default.

To change this, update the API URLs in:
- `app/components/InvoiceUI.tsx`

## Project Structure

```
frontend/
├── app/
│   ├── components/        # React components
│   │   ├── InvoiceUI.tsx
│   │   ├── InvoiceUpload.tsx
│   │   ├── InvoiceDisplay.tsx
│   │   └── StatusIndicator.tsx
│   ├── api/              # API routes (if needed)
│   ├── layout.tsx        # Root layout
│   ├── page.tsx         # Main page
│   └── globals.css      # Global styles
├── lib/
│   └── types.ts         # TypeScript types
└── package.json
```

## Build for Production

```bash
npm run build
npm start
```

## Tech Stack

- **Next.js 14** - React framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **React** - UI library



