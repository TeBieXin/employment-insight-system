# crawler/debug_51job.py
"""
调试51job页面结构
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time


def debug_51job():
    print("=" * 60)
    print("开始调试51job页面")
    print("=" * 60)

    # Chrome选项
    options = Options()
    # options.add_argument('--headless')  # 先不用无头模式,方便观察
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option('excludeSwitches', ['enable-automation'])
    options.add_experimental_option('useAutomationExtension', False)

    try:
        print("\n1. 初始化浏览器...")
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)

        # 反检测
        driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
            'source': '''
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                })
            '''
        })

        print("✓ 浏览器初始化成功\n")

        print("2. 访问51job搜索页...")
        url = "https://we.51job.com/pc/search?keyword=Python开发&searchType=2&jobArea=010000&pageNum=1"
        print(f"URL: {url}")
        driver.get(url)

        print("\n3. 等待页面加载...")
        time.sleep(10)  # 等待更长时间

        print("\n4. 获取页面标题...")
        print(f"页面标题: {driver.title}")

        print("\n5. 检查页面源码...")
        page_source = driver.page_source
        print(f"页面源码长度: {len(page_source)} 字符")

        # 保存完整HTML
        with open('51job_page.html', 'w', encoding='utf-8') as f:
            f.write(page_source)
        print("✓ 完整HTML已保存到: 51job_page.html")

        print("\n6. 保存截图...")
        driver.save_screenshot("51job_screenshot.png")
        print("✓ 截图已保存到: 51job_screenshot.png")

        print("\n7. 尝试查找职位列表元素...")

        # 尝试多种可能的选择器
        selectors = [
            ('.j_joblist', 'CSS: .j_joblist'),
            ('.joblist-item', 'CSS: .joblist-item'),
            ('div[class*="joblist"]', 'CSS: div[class*="joblist"]'),
            ('div[class*="job"]', 'CSS: div[class*="job"]'),
            ('//*[@class="j_joblist"]', 'XPath: //*[@class="j_joblist"]'),
            ('//*[contains(@class, "joblist")]', 'XPath: //*[contains(@class, "joblist")]'),
        ]

        for selector, desc in selectors:
            try:
                if selector.startswith('/'):
                    # XPath
                    elements = driver.find_elements(By.XPATH, selector)
                else:
                    # CSS
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)

                print(f"  {desc}: 找到 {len(elements)} 个元素")

                if elements:
                    print(f"    第一个元素的HTML片段:")
                    print(f"    {elements[0].get_attribute('outerHTML')[:200]}...")

            except Exception as e:
                print(f"  {desc}: 错误 - {e}")

        print("\n8. 尝试执行JavaScript获取数据...")
        try:
            # 尝试获取Vue实例的数据
            js_code = """
                return document.querySelector('#app').__vue__;
            """
            vue_data = driver.execute_script(js_code)
            print(f"Vue数据: {vue_data}")
        except Exception as e:
            print(f"无法获取Vue数据: {e}")

        print("\n9. 查找所有可能包含职位的div...")
        try:
            all_divs = driver.find_elements(By.TAG_NAME, 'div')
            print(f"页面共有 {len(all_divs)} 个div元素")

            # 查找包含"职位"、"薪资"等关键词的div
            job_related = []
            for div in all_divs:
                text = div.text.strip()
                if any(keyword in text for keyword in ['Python', '开发', 'K', '经验', '学历']):
                    class_name = div.get_attribute('class')
                    if class_name and len(text) < 500:  # 过滤太长的文本
                        job_related.append((class_name, text[:100]))

            print(f"\n找到 {len(job_related)} 个可能与职位相关的元素:")
            for i, (cls, text) in enumerate(job_related[:10]):  # 只显示前10个
                print(f"  [{i + 1}] class='{cls}'")
                print(f"      文本: {text}")
                print()

        except Exception as e:
            print(f"查找div时出错: {e}")

        print("\n" + "=" * 60)
        print("调试完成!")
        print("请查看:")
        print("  - 51job_page.html (完整HTML)")
        print("  - 51job_screenshot.png (页面截图)")
        print("=" * 60)

        input("\n按回车键关闭浏览器...")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()

    finally:
        if 'driver' in locals():
            driver.quit()
            print("\n✓ 浏览器已关闭")


if __name__ == "__main__":
    debug_51job()