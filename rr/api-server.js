const express = require('express')
const { spawn } = require('child_process')
const path = require('path')
const cors = require('cors')

const app = express()
const PORT = 3001

// Middleware
app.use(cors())
app.use(express.json())

// Serve static files from the React build
app.use(express.static(path.join(__dirname, 'ruleready/dist')))

// API endpoint for web scraping
app.post('/api/scrape', async (req, res) => {
  const { url } = req.body

  if (!url) {
    return res.status(400).json({ error: 'URL is required' })
  }

  try {
    // Call the Python scraper
    const pythonProcess = spawn('python3', [
      path.join(__dirname, 'ruleready/webScraper/web_scraper_api.py'),
      url
    ], {
      cwd: path.join(__dirname, 'ruleready/webScraper')
    })

    let output = ''
    let errorOutput = ''

    pythonProcess.stdout.on('data', (data) => {
      output += data.toString()
    })

    pythonProcess.stderr.on('data', (data) => {
      errorOutput += data.toString()
    })

    pythonProcess.on('close', (code) => {
      if (code !== 0) {
        console.error('Python script error:', errorOutput)
        return res.status(500).json({ 
          error: 'Scraping failed', 
          details: errorOutput 
        })
      }

      try {
        // Parse the JSON output from the Python script
        const result = JSON.parse(output)
        res.json(result)
      } catch (parseError) {
        console.error('JSON parse error:', parseError)
        console.error('Raw output:', output)
        res.status(500).json({ 
          error: 'Failed to parse scraping results',
          details: output
        })
      }
    })

    // Timeout after 30 seconds
    setTimeout(() => {
      pythonProcess.kill()
      res.status(408).json({ error: 'Scraping timeout' })
    }, 30000)

  } catch (error) {
    console.error('Scraping error:', error)
    res.status(500).json({ error: 'Internal server error' })
  }
})

// Health check endpoint
app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', timestamp: new Date().toISOString() })
})

// Serve React app for all other routes
app.get('*', (req, res) => {
  // Only serve React app if the dist folder exists
  const distPath = path.join(__dirname, 'ruleready/dist/index.html')
  if (require('fs').existsSync(distPath)) {
    res.sendFile(distPath)
  } else {
    res.json({ message: 'API server running. React app not built yet.' })
  }
})

app.listen(PORT, () => {
  console.log(`API server running on http://localhost:${PORT}`)
  console.log(`Web scraping endpoint: http://localhost:${PORT}/api/scrape`)
})
