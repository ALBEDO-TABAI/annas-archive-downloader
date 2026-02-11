#!/usr/bin/env python3
"""Anna's Archive book downloader - Playwright-based."""

import asyncio
import os
import re
from urllib.parse import quote, urljoin

import click
from rich.console import Console
from rich.table import Table
from playwright.async_api import async_playwright

console = Console()

DEFAULT_ANNAS_URL = "https://annas-archive.li"
DEFAULT_OUTPUT_DIR = "/Users/maijiahui/Downloads/NEWBOOK"

# 支持的语言代码映射
LANGUAGE_CODES = {
    'zh': 'zh',      # 中文
    'chinese': 'zh',
    '中文': 'zh',
    'en': 'en',      # 英文
    'english': 'en',
    '英文': 'en',
    'ja': 'ja',      # 日文
    'japanese': 'ja',
    '日文': 'ja',
    'ko': 'ko',      # 韩文
    'korean': 'ko',
    'de': 'de',      # 德文
    'german': 'de',
    'fr': 'fr',      # 法文
    'french': 'fr',
    'ru': 'ru',      # 俄文
    'russian': 'ru',
    'es': 'es',      # 西班牙文
    'spanish': 'es',
}


async def search_and_download(query, format_filter, lang_filter, output_dir, headless, limit, base_url, auto, member_key):
    """Search and download with browser automation."""
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=headless,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = await browser.new_context(
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            accept_downloads=True
        )
        
        # Set member key as cookie if provided
        if member_key:
            domain = base_url.replace('https://', '').replace('http://', '')
            await context.add_cookies([
                {'name': 'aa_logged_in', 'value': member_key, 'domain': domain, 'path': '/'}
            ])
            console.print("[dim]Using member key[/dim]")
        
        page = await context.new_page()
        
        try:
            # Build search URL with filters
            search_params = [f"q={quote(query)}"]
            
            # Add language filter if specified
            if lang_filter:
                lang_code = LANGUAGE_CODES.get(lang_filter.lower(), lang_filter.lower())
                search_params.append(f"lang={lang_code}")
                console.print(f"[dim]Language filter: {lang_code}[/dim]")
            
            # Add format filter to URL if specified
            if format_filter:
                ext = format_filter.lower()
                search_params.append(f"ext={ext}")
                console.print(f"[dim]Format filter: {ext}[/dim]")
            
            search_url = f"{base_url}/search?{'&'.join(search_params)}"
            console.print(f"[dim]Searching: {query}[/dim]")
            
            with console.status("[blue]Loading search results...[/blue]"):
                await page.goto(search_url, wait_until="networkidle", timeout=60000)
                await asyncio.sleep(2)
            
            # Extract books from search results
            books_data = await page.evaluate(r'''() => {
                const results = [];
                const links = document.querySelectorAll('a.js-vim-focus');
                
                links.forEach((link, idx) => {
                    if (idx >= 20) return;
                    
                    const href = link.getAttribute('href');
                    if (!href || !href.includes('/md5/')) return;
                    
                    const titleEl = link.querySelector('h3');
                    const title = titleEl ? titleEl.textContent.trim() : link.textContent.trim();
                    
                    const container = link.closest('div');
                    let format = '', size = '', year = '';
                    
                    if (container) {
                        const text = container.textContent;
                        const formatMatch = text.match(/(EPUB|PDF|MOBI|AZW3|DJVU|CBR|CBZ)/i);
                        if (formatMatch) format = formatMatch[1];
                        
                        const sizeMatch = text.match(/([\d.]+ *[KMGT]?B)/i);
                        if (sizeMatch) size = sizeMatch[1];
                        
                        const yearMatch = text.match(/(19|20)\d{2}/);
                        if (yearMatch) year = yearMatch[0];
                    }
                    
                    results.push({
                        index: results.length + 1,
                        href: href,
                        title: title.substring(0, 80),
                        format: format.toUpperCase(),
                        size: size,
                        year: year,
                        md5: href.match(/\/md5\/([a-f0-9]+)/i)?.[1] || ''
                    });
                });
                
                return results;
            }''')
            
            if not books_data:
                console.print("[red]No books found.[/red]")
                return
            
            books = books_data[:limit]
            
            if format_filter:
                books = [b for b in books if format_filter.lower() in (b.get('format') or '').lower()]
            
            if not books:
                console.print("[red]No books matching format filter.[/red]")
                return
            
            # Display results
            table = Table(title=f"Found {len(books)} Books", show_lines=True)
            table.add_column("#", style="cyan", justify="center", width=4)
            table.add_column("Title", style="green", max_width=50)
            table.add_column("Format", style="blue", width=8)
            table.add_column("Size", style="magenta", width=10)
            
            for b in books:
                table.add_row(str(b['index']), b.get('title', 'Unknown')[:50], 
                              b.get('format') or 'N/A', b.get('size') or 'N/A')
            
            console.print(table)
            
            # Selection
            if auto:
                selected = books[0]
            else:
                choice = click.prompt("\nSelect book (number)", type=int, default=1)
                if choice < 1 or choice > len(books):
                    console.print("[red]Invalid selection.[/red]")
                    return
                selected = books[choice - 1]
            
            console.print(f"\n[green]Selected:[/green] {selected.get('title', 'Unknown')}")
            
            # Navigate to book detail page
            book_url = urljoin(base_url, selected['href'])
            console.print(f"[dim]Opening book page...[/dim]")
            
            await page.goto(book_url, wait_until="networkidle", timeout=60000)
            await asyncio.sleep(2)
            
            # Prepare output
            ext = (selected.get('format') or 'pdf').lower()
            safe_title = re.sub(r'[^\w\s-]', '', selected.get('title', 'book')).strip()[:50]
            filename = f"{safe_title}.{ext}"
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, filename)
            
            # Get all download options
            download_links = await page.evaluate('''() => {
                const links = [];
                document.querySelectorAll('a.js-download-link').forEach(a => {
                    const href = a.getAttribute('href');
                    const text = a.innerText.trim();
                    if (href) {
                        links.push({
                            href: href,
                            text: text,
                            isFast: href.includes('/fast_download/'),
                            isSlow: href.includes('/slow_download/'),
                            isExternal: !href.startsWith('/')
                        });
                    }
                });
                return links;
            }''')
            
            if not download_links:
                # Try showing external downloads
                try:
                    show_btn = await page.wait_for_selector('a.js-show-external-button', timeout=3000)
                    if show_btn:
                        await show_btn.click()
                        await asyncio.sleep(1)
                        download_links = await page.evaluate('''() => {
                            const links = [];
                            document.querySelectorAll('a.js-download-link').forEach(a => {
                                const href = a.getAttribute('href');
                                const text = a.innerText.trim();
                                if (href) links.push({ href, text, isExternal: !href.startsWith('/') });
                            });
                            return links;
                        }''')
                except:
                    pass
            
            if not download_links:
                console.print("[red]No download links found.[/red]")
                return
            
            # Priority: slow > external (LibGen) > fast (needs membership)
            slow_links = [l for l in download_links if l.get('isSlow')]
            external_links = [l for l in download_links if l.get('isExternal') and 'libgen' in l.get('href', '').lower()]
            fast_links = [l for l in download_links if l.get('isFast')]
            
            console.print(f"[dim]Found: {len(slow_links)} slow, {len(external_links)} libgen, {len(fast_links)} fast[/dim]")
            
            # Try slow download first (most reliable for free users)
            if slow_links:
                link = slow_links[0]
                console.print(f"[dim]Trying slow download: {link['text'][:40]}...[/dim]")
                
                # Click the slow download link
                btn = await page.query_selector(f'a.js-download-link[href="{link["href"]}"]')
                if btn:
                    await btn.click()
                    console.print("[dim]Waiting for download page (may take 10-60 seconds)...[/dim]")
                    
                    # Wait for the download page to load and handle verification
                    for attempt in range(12):  # Wait up to 60 seconds
                        await asyncio.sleep(5)
                        
                        # Check for download button
                        try:
                            download_btn = await page.query_selector('a:has-text("Download now")')
                            if not download_btn:
                                download_btn = await page.query_selector('a:has-text("📚")')
                            
                            if download_btn:
                                console.print("[green]Download button found![/green]")
                                
                                try:
                                    async with page.expect_download(timeout=120000) as download_info:
                                        await download_btn.click()
                                    
                                    download = await download_info.value
                                    suggested_name = download.suggested_filename
                                    if suggested_name:
                                        output_path = os.path.join(output_dir, suggested_name)
                                    
                                    await download.save_as(output_path)
                                    
                                    if os.path.exists(output_path):
                                        size = os.path.getsize(output_path)
                                        console.print(f"\n[green]✅ Downloaded![/green] {output_path}")
                                        console.print(f"[dim]Size:[/dim] {size / 1024 / 1024:.2f} MB")
                                        return
                                except Exception as e:
                                    console.print(f"[yellow]Download error: {e}[/yellow]")
                                    break
                        except:
                            pass
                        
                        console.print(f"[dim]Waiting... ({(attempt+1)*5}s)[/dim]")
            
            # Try LibGen external link as fallback
            if external_links:
                link = external_links[0]
                console.print(f"\n[yellow]Trying external mirror: {link['href'][:50]}...[/yellow]")
                
                await page.goto(link['href'], wait_until="domcontentloaded", timeout=60000)
                await asyncio.sleep(3)
                
                # LibGen has direct download link on GET button
                try:
                    get_btn = await page.query_selector('a:has-text("GET"), a:has-text("Download")')
                    if get_btn:
                        async with page.expect_download(timeout=120000) as download_info:
                            await get_btn.click()
                        
                        download = await download_info.value
                        suggested_name = download.suggested_filename or filename
                        output_path = os.path.join(output_dir, suggested_name)
                        await download.save_as(output_path)
                        
                        if os.path.exists(output_path):
                            size = os.path.getsize(output_path)
                            console.print(f"\n[green]✅ Downloaded![/green] {output_path}")
                            console.print(f"[dim]Size:[/dim] {size / 1024 / 1024:.2f} MB")
                            return
                except Exception as e:
                    console.print(f"[yellow]External download failed: {e}[/yellow]")
            
            console.print("[red]Download failed. Try manually in browser.[/red]")
                        
        finally:
            if not headless:
                console.print("\n[dim]Press Enter to close browser...[/dim]")
                input()
            await browser.close()


@click.command()
@click.argument('query', required=False)
@click.option('--format', '-f', help='Filter by format (epub, pdf, etc.)')
@click.option('--lang', '-L', help='Filter by language (zh/chinese/中文, en/english, ja, ko, etc.)')
@click.option('--output', '-o', default=DEFAULT_OUTPUT_DIR, help='Output directory')
@click.option('--headless/--headed', default=False, help='Headless mode (default: headed)')
@click.option('--limit', '-l', default=10, help='Max results to show')
@click.option('--url', default=DEFAULT_ANNAS_URL, help='Anna\'s Archive URL')
@click.option('--auto/--no-auto', default=False, help='Auto-download first result')
@click.option('--key', '-k', envvar='ANNAS_KEY', help='Member key for fast downloads')
def main(query, format, lang, output, headless, limit, url, auto, key):
    """Anna's Archive book downloader.
    
    Examples:
        ./aget "python programming"
        ./aget "百年孤独" --lang zh --format epub
        ./aget "machine learning" --lang en --auto
        ./aget "深度学习" -L 中文 -f pdf
    """
    if not query:
        click.echo("Usage: aget <search query>")
        click.echo("Example: aget 'python programming'")
        return
    
    asyncio.run(search_and_download(query, format, lang, output, headless, limit, url, auto, key))


if __name__ == '__main__':
    main()
