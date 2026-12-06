#!/usr/bin/env node
/**
 * generate-report.js - PRデータからHTMLレポートを生成
 *
 * 使用方法:
 *   node generate-report.js [options]
 *
 * Options:
 *   --days <n>        今日を含むUTC暦日n日間のPRを取得 (default: 7)
 *   --author <name>   特定の著者でフィルタ
 *   --repo <owner/repo>  リポジトリを指定
 *   --output <file>   出力ファイル名 (default: client-report-YYYY-MM-DD.html)
 *   --template <file> 作業ディレクトリ基準のテンプレート (default: bundled client-report.html)
 *   --input <file>    保存済み gh pr list JSON（--repo 必須、通信なし）
 *   --as-of <iso>     UTCの報告基準時刻 (default: now)
 *   --json            JSONデータのみ出力
 *
 * 例:
 *   node generate-report.js --days 30 --author simota
 *   node generate-report.js --repo owner/repo --output report.html
 */

const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

// ============================================
// Configuration
// ============================================

// Formula: lines/100 + files/4, rounded to half hours, minimum 0.5h.
const MAX_SAFE_CENTS = BigInt(Number.MAX_SAFE_INTEGER);

// ============================================
// Argument Parsing
// ============================================

function parseArgs() {
  const args = process.argv.slice(2);
  const options = {
    days: 7,
    author: null,
    repo: null,
    output: null,
    template: path.join(__dirname, '../templates/client-report.html'),
    json: false,
    input: null,
    asOf: new Date().toISOString(),
    generatedAt: new Date().toISOString(),
  };

  for (let i = 0; i < args.length; i++) {
    const flag = args[i];
    if (['--days', '--author', '--repo', '--output', '--template', '--input', '--as-of'].includes(flag)
        && (!args[i + 1] || args[i + 1].startsWith('--'))) {
      throw new Error(`Missing value for ${flag}`);
    }
    switch (flag) {
      case '--days':
        if (!/^[1-9]\d*$/.test(args[++i]) || Number(args[i]) > 36600) {
          throw new Error('--days must be an integer between 1 and 36600');
        }
        options.days = Number(args[i]);
        break;
      case '--author':
        options.author = args[++i];
        break;
      case '--repo':
        options.repo = args[++i];
        break;
      case '--output':
        options.output = args[++i];
        break;
      case '--template':
        options.template = path.resolve(args[++i]);
        break;
      case '--input':
        options.input = path.resolve(args[++i]);
        break;
      case '--as-of':
        options.asOf = utcInstant(args[++i], '--as-of');
        break;
      case '--json':
        options.json = true;
        break;
      case '--help':
        console.log(`
Usage: node generate-report.js [options]

Options:
  --days <n>          UTC calendar days including today (1-36600, default: 7)
  --author <name>     Filter by author
  --repo <owner/repo> Specify repository
  --output <file>     Output file name
  --template <file>   Template file path
  --input <file>      Saved gh PR JSON array (requires --repo; no gh/network)
  --as-of <iso>       Reporting cutoff, YYYY-MM-DDTHH:mm:ss[.SSS]Z (default: now)
  --json              Output JSON data only
  --help              Show this help
`);
        process.exit(0);
      default:
        throw new Error(`Unknown option: ${flag}`);
    }
  }

  if (options.repo && !/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(options.repo)) {
    throw new Error('--repo must be owner/repo');
  }
  if (options.input && !options.repo) {
    throw new Error('--input requires --repo to identify the report source');
  }
  if (options.input && options.author === '@me') {
    throw new Error('Use an explicit author login with --input; @me needs GitHub authentication');
  }
  if (options.input && !fs.statSync(options.input).isFile()) {
    throw new Error('Input must be a JSON file');
  }
  if (!options.json && !fs.statSync(options.template).isFile()) {
    throw new Error(`Template is not a file: ${options.template}`);
  }
  if (!options.json) {
    options.output = path.resolve(options.output || `client-report-${options.asOf.split('T')[0]}.html`);
    validateOutput(options);
  }
  return options;
}

function utcInstant(value, field) {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,3})?Z$/.test(value)) {
    throw new Error(`${field} must be a UTC ISO timestamp ending in Z`);
  }
  const date = new Date(value);
  if (!Number.isFinite(date.getTime()) || date.toISOString().slice(0, 19) !== value.slice(0, 19)) {
    throw new Error(`${field} is not a valid calendar timestamp`);
  }
  return date.toISOString();
}

function validateOutput(options) {
  let output;
  try { output = fs.lstatSync(options.output); } catch (error) {
    if (error.code !== 'ENOENT') throw error;
  }
  if (output && (!output.isFile() || output.isSymbolicLink())) {
    throw new Error('Output must be a regular file, not a symlink or directory');
  }
  for (const source of [options.template, options.input].filter(Boolean)) {
    const input = fs.statSync(source);
    if (path.resolve(source) === options.output
        || (output && input.dev === output.dev && input.ino === output.ino)) {
      throw new Error('Input/template and output must be different files');
    }
  }
  return output;
}

// ============================================
// Date Utilities (Cross-platform)
// ============================================

function getStartDate(days, asOf) {
  const date = new Date(asOf);
  date.setUTCDate(date.getUTCDate() - days + 1);
  return date.toISOString().split('T')[0];
}

function formatDate(isoString) {
  if (!isoString) return '-';
  const date = new Date(isoString);
  return `${String(date.getUTCMonth() + 1).padStart(2, '0')}/${String(date.getUTCDate()).padStart(2, '0')}`;
}

function formatDateFull(isoString) {
  if (!isoString) return '-';
  const date = new Date(isoString);
  return `${date.getUTCFullYear()}年${date.getUTCMonth() + 1}月${date.getUTCDate()}日`;
}

// ============================================
// GitHub CLI Wrapper
// ============================================

function fetchPRs(options) {
  const startDate = getStartDate(options.days, options.asOf);

  if (options.input) {
    return selectPRs(JSON.parse(fs.readFileSync(options.input, 'utf-8')), options);
  }
  const args = ['pr', 'list', '--state', 'merged', '--limit', '501',
    '--search', `merged:>=${startDate} merged:<=${options.asOf.split('T')[0]}`,
    '--json', 'number,title,author,createdAt,mergedAt,additions,deletions,changedFiles,labels,url'];
  if (options.repo) args.push('--repo', options.repo);
  if (options.author) args.push('--author', options.author);

  const result = execFileSync('gh', args, { encoding: 'utf-8', maxBuffer: 10 * 1024 * 1024 });
  const prs = JSON.parse(result);
  if (!Array.isArray(prs)) throw new Error('GitHub returned an invalid PR list');
  if (prs.length > 500) {
    throw new Error('More than 500 PRs match; narrow --days or --author to avoid a partial report');
  }
  return selectPRs(prs, options);
}

function selectPRs(prs, options) {
  if (!Array.isArray(prs)) throw new Error('Input must be a PR array');
  const seen = new Set();
  const totals = { additions: 0, deletions: 0, changedFiles: 0 };
  const validated = prs.map((pr, index) => {
    const at = `PR record ${index + 1}`;
    if (!pr || typeof pr !== 'object' || Array.isArray(pr)) throw new Error(`${at} must be an object`);
    if (!Number.isSafeInteger(pr.number) || pr.number <= 0 || seen.has(pr.number)) {
      throw new Error(`${at} has an invalid or duplicate PR number`);
    }
    seen.add(pr.number);
    for (const field of ['title', 'url']) {
      if (typeof pr[field] !== 'string') throw new Error(`${at}.${field} must be a string`);
    }
    if (pr.author !== null && (!pr.author || typeof pr.author.login !== 'string')) {
      throw new Error(`${at}.author must have a login or be null`);
    }
    if (!Array.isArray(pr.labels) || pr.labels.some(label => !label || typeof label.name !== 'string')) {
      throw new Error(`${at}.labels must contain named label objects`);
    }
    for (const field of Object.keys(totals)) {
      if (!Number.isSafeInteger(pr[field]) || pr[field] < 0) {
        throw new Error(`${at}.${field} must be a nonnegative safe integer; missing data are not zero`);
      }
      totals[field] += pr[field];
      if (!Number.isSafeInteger(totals[field])) throw new Error(`Input ${field} total exceeds safe integer precision`);
    }
    if (!Number.isSafeInteger(totals.additions + totals.deletions)) {
      throw new Error('Input changed-line total exceeds safe integer precision');
    }
    const createdAt = utcInstant(pr.createdAt, `${at}.createdAt`);
    const mergedAt = utcInstant(pr.mergedAt, `${at}.mergedAt`);
    if (createdAt > mergedAt) throw new Error(`${at} was merged before it was created`);
    return { ...pr, createdAt, mergedAt };
  });
  options.sourceRecords = validated.length;
  const start = `${getStartDate(options.days, options.asOf)}T00:00:00.000Z`;
  return validated.filter(pr => pr.mergedAt >= start && pr.mergedAt <= options.asOf
    && (!options.input || !options.author || pr.author?.login.toLowerCase() === options.author.toLowerCase()));
}

function getRepoName(options) {
  if (options.repo) return options.repo;

  const result = execFileSync('gh', ['repo', 'view', '--json', 'nameWithOwner', '-q', '.nameWithOwner'], {
      encoding: 'utf-8'
    });
  const name = result.trim();
  if (!/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(name)) throw new Error('Cannot identify repository; pass --repo');
  return name;
}

// ============================================
// Work Hours Calculation
// ============================================

function calculateWorkHours(pr) {
  const { additions, deletions, changedFiles } = pr;
  // Round in integer arithmetic; an extreme but valid integer must not silently
  // lose its half-hour at a binary floating-point boundary.
  const hundredthsOfHalfHour = (BigInt(additions) + BigInt(deletions)) * 2n
    + BigInt(changedFiles) * 50n;
  const rounded = (hundredthsOfHalfHour + 50n) / 100n;
  const units = rounded > 0n ? rounded : 1n;
  if (units * 75n > MAX_SAFE_CENTS) throw new Error('Estimated hours exceed safe cent precision');
  return Number(units) / 2;
}

function hoursRange(hours) {
  const halfHours = hours * 2;
  if (!Number.isSafeInteger(halfHours)) throw new Error('Estimated hours exceed safe integer precision');
  const units = BigInt(halfHours);
  if (units * 75n > MAX_SAFE_CENTS) throw new Error('Estimated hours exceed safe cent precision');
  return { min: Number(units * 35n) / 100, max: Number(units * 75n) / 100 };
}

function rangeText(range) {
  return `${range.min.toFixed(2)}–${range.max.toFixed(2)}`;
}

function detectCategory(pr) {
  const title = pr.title.toLowerCase();
  const labels = (pr.labels || []).map(l => l.name.toLowerCase());

  // Conventional Commit scopes and breaking-change markers are optional.
  const prefix = title.match(/^(feat|feature|fix|bugfix|refactor|docs|doc|test|tests|chore|perf|style)(?:\([^)]*\))?!?:/);
  if (prefix) {
    const aliases = { feature: 'feat', bugfix: 'fix', doc: 'docs', tests: 'test' };
    return aliases[prefix[1]] || prefix[1];
  }

  // Check labels
  if (labels.includes('enhancement') || labels.includes('feature')) return 'feat';
  if (labels.includes('bug') || labels.includes('bugfix')) return 'fix';
  if (labels.includes('documentation')) return 'docs';
  if (labels.includes('refactoring')) return 'refactor';

  return 'other';
}

// ============================================
// Data Aggregation
// ============================================

function aggregateData(prs, options) {
  const startDate = getStartDate(options.days, options.asOf);
  const endDate = options.asOf.split('T')[0];

  // Process each PR
  const processedPRs = prs.map((pr, index) => ({
    no: index + 1,
    number: pr.number,
    title: pr.title,
    author: pr.author?.login || 'unknown',
    category: detectCategory(pr),
    hours: calculateWorkHours(pr),
    hoursRange: hoursRange(calculateWorkHours(pr)),
    additions: pr.additions,
    deletions: pr.deletions,
    changedFiles: pr.changedFiles,
    createdAt: pr.createdAt,
    mergedAt: pr.mergedAt,
    mergedDate: formatDate(pr.mergedAt),
    url: pr.url,
  }));

  // Aggregate by category
  const byCategory = {};
  processedPRs.forEach(pr => {
    if (!byCategory[pr.category]) {
      byCategory[pr.category] = { count: 0, hours: 0 };
    }
    byCategory[pr.category].count++;
    byCategory[pr.category].hours += pr.hours;
  });

  // Aggregate by date
  const byDate = {};
  processedPRs.forEach(pr => {
    const date = pr.mergedAt?.split('T')[0];
    if (date) {
      if (!byDate[date]) {
        byDate[date] = { count: 0, hours: 0 };
      }
      byDate[date].count++;
      byDate[date].hours += pr.hours;
    }
  });

  // Calculate totals
  const totalHours = processedPRs.reduce((sum, pr) => sum + pr.hours, 0);
  const totalAdditions = processedPRs.reduce((sum, pr) => sum + pr.additions, 0);
  const totalDeletions = processedPRs.reduce((sum, pr) => sum + pr.deletions, 0);

  return {
    meta: {
      projectName: getRepoName(options),
      author: options.author || 'All Contributors',
      startDate,
      endDate,
      startDateFormatted: formatDateFull(startDate),
      endDateFormatted: formatDateFull(endDate),
      generatedAt: options.generatedAt,
      generatedAtFormatted: formatDateFull(options.generatedAt),
      reportingCutoff: options.asOf,
      source: options.input ? 'file' : 'github',
      sourceRecords: options.sourceRecords,
      selectedRecords: processedPRs.length,
    },
    summary: {
      totalTasks: processedPRs.length,
      totalHours: totalHours.toFixed(1),
      totalHoursRange: hoursRange(totalHours),
      totalAdditions: `+${totalAdditions.toLocaleString()}`,
      totalDeletions: `-${totalDeletions.toLocaleString()}`,
      netChange: totalAdditions - totalDeletions,
      completionRate: null,
    },
    prs: processedPRs,
    byCategory,
    byDate,
    charts: {
      daily: generateDailyChartData(byDate, startDate, options.days),
      category: generateCategoryChartData(byCategory),
    },
  };
}

function generateDailyChartData(byDate, startDate, days) {
  const labels = [];
  const data = [];
  const start = new Date(startDate);

  for (let i = 0; i < days; i++) {
    const date = new Date(start);
    date.setUTCDate(start.getUTCDate() + i);
    const dateStr = date.toISOString().split('T')[0];
    const label = `${date.getUTCMonth() + 1}/${date.getUTCDate()}`;

    labels.push(label);
    data.push(byDate[dateStr]?.hours || 0);
  }

  return { labels, data };
}

function generateCategoryChartData(byCategory) {
  const categoryLabels = {
    feat: 'Feature',
    fix: 'Bug Fix',
    refactor: 'Refactor',
    docs: 'Documentation',
    test: 'Test',
    chore: 'Chore',
    perf: 'Performance',
    style: 'Style',
    other: 'Other',
  };

  const labels = [];
  const data = [];

  Object.entries(byCategory)
    .sort((a, b) => b[1].hours - a[1].hours)
    .forEach(([cat, stats]) => {
      labels.push(`${categoryLabels[cat] || cat} (${stats.hours.toFixed(1)}h)`);
      data.push(stats.hours);
    });

  return { labels, data };
}

// ============================================
// HTML Generation
// ============================================

function generateHTML(data, templatePath) {
  const html = fs.readFileSync(templatePath, 'utf-8');
  const textValues = {
    PROJECT_NAME: data.meta.projectName,
    AUTHOR: data.meta.author,
    START_DATE: data.meta.startDateFormatted,
    END_DATE: data.meta.endDateFormatted,
    GENERATED_DATE: data.meta.generatedAtFormatted,
    TOTAL_TASKS: data.summary.totalTasks,
    TOTAL_HOURS: data.summary.totalHours,
    TOTAL_HOURS_RANGE: rangeText(data.summary.totalHoursRange),
    TOTAL_ADDITIONS: data.summary.totalAdditions,
    TOTAL_DELETIONS: data.summary.totalDeletions,
    COMPLETION_RATE: '不明（対象全件の母数なし）',
    REPORTING_CUTOFF: data.meta.reportingCutoff,
    DATA_SOURCE: data.meta.source === 'file' ? '保存済みPRエクスポート（網羅性は未確認）' : 'GitHubのマージ済みPR',
    SOURCE_RECORDS: data.meta.sourceRecords,
    SELECTED_RECORDS: data.meta.selectedRecords,
  };
  const values = Object.fromEntries(Object.entries(textValues)
    .map(([key, value]) => [key, escapeHtml(value)]));
  Object.assign(values, {
    TABLE_ROWS: generateTableRows(data.prs),
    DAILY_LABELS: JSON.stringify(data.charts.daily.labels),
    DAILY_DATA: JSON.stringify(data.charts.daily.data),
    CATEGORY_LABELS: JSON.stringify(data.charts.category.labels),
    CATEGORY_DATA: JSON.stringify(data.charts.category.data),
    DAILY_CHART: generateBarChart(data.charts.daily, 'daily', '日別の参考推定工数'),
    CATEGORY_CHART: generateBarChart(data.charts.category, 'category', 'カテゴリ別の参考推定工数'),
  });
  // Inspect the original template only: a title may legitimately contain {{TEXT}}.
  for (const [, key] of html.matchAll(/\{\{([\s\S]*?)\}\}/g)) {
    if (!Object.hasOwn(values, key.trim())) throw new Error(`Unknown template field: ${key}`);
  }
  // A single callback pass avoids interpreting $& or template-looking user text.
  return html.replace(/\{\{([\s\S]*?)\}\}/g, (match, key) => values[key.trim()]);
}

function generateBarChart(chart, id, title) {
  // Server-rendered SVG has no script, CDN, font download, or animation dependency.
  // Keep every bucket in the SVG, including zero days; split long windows for print.
  const max = Math.max(1, ...chart.data);
  const chunks = [];
  for (let offset = 0; offset < chart.labels.length; offset += 31) {
    const labels = chart.labels.slice(offset, offset + 31);
    const height = 42 + labels.length * 24;
    const rows = labels.map((label, i) => {
      const value = chart.data[offset + i];
      const y = 34 + i * 24;
      return `<g data-value="${value}"><text x="4" y="${y + 12}">${escapeHtml(label)}</text>`
        + `<rect x="190" y="${y}" width="${(230 * value / max).toFixed(2)}" height="16" fill="#34495e"/>`
        + `<text x="430" y="${y + 12}">${value.toFixed(1)}h</text></g>`;
    }).join('\n');
    chunks.push(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 ${height}" role="img" aria-labelledby="${id}-${offset}" style="width:100%;height:auto;break-inside:avoid;font:12px sans-serif">`
      + `<title id="${id}-${offset}">${escapeHtml(title)}</title>`
      + `<text x="4" y="18">${escapeHtml(title)}（基準値）</text>${rows}</svg>`);
  }
  if (!chart.data.some(value => value > 0)) {
    chunks.unshift('<p class="text-muted">対象期間のマージ済みPRはありません。</p>');
  }
  return chunks.join('\n');
}

function generateTableRows(prs) {
  return prs.map(pr => `
        <tr>
          <td class="text-center">${pr.no}</td>
          <td>${escapeHtml(pr.title)}</td>
          <td class="text-center"><span class="category-tag category-${pr.category}">${pr.category.toUpperCase()}</span></td>
          <td class="text-right font-mono">${rangeText(pr.hoursRange)}h<br><small>基準 ${pr.hours.toFixed(1)}h</small></td>
          <td class="text-center">${pr.mergedDate}</td>
          <td class="text-center"><span class="status-complete">マージ済み</span></td>
        </tr>`).join('\n');
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

// ============================================
// Main
// ============================================

function main() {
  const options = parseArgs();

  console.error(options.input ? 'Reading PR export...' : 'Fetching PRs...');
  const prs = fetchPRs(options);
  console.error(`Found ${prs.length} PRs`);

  if (prs.length === 0) {
    console.error('No PRs found in the specified period.');
  }

  console.error('Aggregating data...');
  const data = aggregateData(prs, options);

  if (options.json) {
    console.log(JSON.stringify(data, null, 2));
    return;
  }

  console.log('Generating HTML...');
  const html = generateHTML(data, options.template);

  publishHTML(html, options);
  console.log(`Report generated: ${options.output}`);
}

function publishHTML(html, options) {
  const directory = fs.mkdtempSync(path.join(path.dirname(options.output), '.client-report.'));
  let published = false;
  try {
    const staged = path.join(directory, 'report.html');
    fs.writeFileSync(staged, html, { encoding: 'utf-8', flag: 'wx' });
    const previous = validateOutput(options);
    if (previous) fs.chmodSync(staged, previous.mode & 0o777);
    fs.renameSync(staged, options.output);
    published = true;
  } finally {
    try {
      fs.rmSync(directory, { recursive: true, force: true });
    } catch (error) {
      // Once rename commits the report, cleanup cannot truthfully be called a
      // failed publication. Before commit, preserve the original thrown error.
      console.error(`Warning: ${published ? 'report published; ' : ''}could not remove temporary directory ${directory}: ${error.message}`);
    }
  }
}

try {
  main();
} catch (error) {
  console.error('Error:', error.message);
  process.exitCode = 1;
}
