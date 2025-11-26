"""
Automation Player - Executes recorded automation workflows
"""
from typing import List, Dict, Any, Optional, Callable
from datetime import datetime
import time
import json
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException

from automation.recorder import RecordedAction, RecordedActionType


class AutomationPlayer:
    """Plays back recorded automation workflows"""
    
    def __init__(self, driver: Optional[WebDriver] = None):
        self.driver = driver
        self.actions: List[RecordedAction] = []
        self.is_playing = False
        self.is_paused = False
        self.current_step = 0
        self.on_action_executed: Optional[Callable] = None
        self.on_error: Optional[Callable] = None
        self.on_complete: Optional[Callable] = None
        self.playback_speed = 1.0  # 1.0 = normal speed
        self.wait_timeout = 10  # seconds
    
    def load_workflow(self, filepath: str) -> None:
        """Load workflow from JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.actions = [RecordedAction.from_dict(a) for a in data['actions']]
        print(f"📂 Loaded workflow: {data['session_name']} ({len(self.actions)} actions)")
    
    def set_driver(self, driver: WebDriver) -> None:
        """Set the WebDriver instance"""
        self.driver = driver
    
    def play(self, driver: Optional[WebDriver] = None, start_node_params: Optional[Dict[str, Any]] = None) -> None:
        """Play the workflow"""
        if driver:
            self.driver = driver
        
        if not self.driver:
            raise ValueError("No WebDriver instance available")
        
        self.is_playing = True
        self.is_paused = False
        self.current_step = 0
        
        # Check for human-like mouse emulation
        self.emulate_human_mouse = False
        if start_node_params and start_node_params.get('emulate_human_mouse'):
            self.emulate_human_mouse = True
            print("🟢 Human-like mouse emulation ENABLED")
        else:
            print("⚪ Human-like mouse emulation DISABLED")

        print(f"▶️ Playing workflow with {len(self.actions)} actions...")

        for i, action in enumerate(self.actions):
            if not self.is_playing:
                print("⏹️ Playback stopped")
                break
            
            while self.is_paused:
                time.sleep(0.1)
            
            self.current_step = i
            
            try:
                self._execute_action(action)
                
                if self.on_action_executed:
                    self.on_action_executed(i, action)
                
                # Apply playback speed delay
                if i < len(self.actions) - 1:
                    next_action = self.actions[i + 1]
                    delay = (next_action.timestamp - action.timestamp) / self.playback_speed
                    if delay > 0:
                        time.sleep(min(delay, 5.0))  # Cap at 5 seconds
                
            except Exception as e:
                error_msg = f"Error executing action {i}: {str(e)}"
                print(f"❌ {error_msg}")
                
                if self.on_error:
                    self.on_error(i, action, str(e))
                else:
                    raise
        
        self.is_playing = False
        print("✅ Workflow playback completed")
        
        if self.on_complete:
            self.on_complete()
    
    def _execute_action(self, action: RecordedAction) -> None:
        """Execute a single action"""
        action_type = action.action_type
        
        print(f"🎬 Executing: {action_type.value}")
        
        if action_type == RecordedActionType.NAVIGATE:
            self._execute_navigate(action)
        elif action_type == RecordedActionType.CLICK:
            self._execute_click(action)
        elif action_type == RecordedActionType.TYPE:
            self._execute_type(action)
        elif action_type == RecordedActionType.SELECT:
            self._execute_select(action)
        elif action_type == RecordedActionType.SCROLL:
            self._execute_scroll(action)
        elif action_type == RecordedActionType.WAIT:
            self._execute_wait(action)
        elif action_type == RecordedActionType.SCREENSHOT:
            self._execute_screenshot(action)
        elif action_type == RecordedActionType.JAVASCRIPT:
            self._execute_javascript(action)
        elif getattr(action_type, 'value', None) == 'activate_tab':
            self._execute_activate_tab(action)

    def _execute_activate_tab(self, action: RecordedAction) -> None:
        """Execute activate tab action"""
        from automation.actions import ActivateTabAction
        tab_type = action.selector if action.selector in ['index', 'contains'] else 'index'
        tab_value = action.value if action.value is not None else '0'
        act = ActivateTabAction(tab_type=tab_type, tab_value=tab_value)
        result = act.execute({'driver': self.driver})
        print(f"  → ActivateTab: {result.message}")
    
    def _execute_navigate(self, action: RecordedAction) -> None:
        """Execute navigate action"""
        if action.url:
            self.driver.get(action.url)
            print(f"  → Navigated to: {action.url}")
    
    def _execute_click(self, action: RecordedAction) -> None:
        """Execute click action"""
        if action.selector:
            element = self._find_element(action.selector)
            if element:
                if getattr(self, 'emulate_human_mouse', False):
                    self._human_like_mouse_move_and_click(element)
                else:
                    element.click()
                print(f"  → Clicked: {action.selector}")

    def _human_like_mouse_move_and_click(self, element):
        """Stub for human-like mouse movement and click"""
        # You can implement real mouse movement using pyautogui or selenium actions
        # For now, just print and click
        print("    [Human-like mouse] Moving to element...")
        # Simulate delay and movement
        time.sleep(0.3)
        element.click()
        print("    [Human-like mouse] Clicked element.")
    
    def _execute_type(self, action: RecordedAction) -> None:
        """Execute type action"""
        if action.selector and action.value:
            element = self._find_element(action.selector)
            if element:
                element.clear()
                element.send_keys(action.value)
                print(f"  → Typed '{action.value}' into: {action.selector}")
    
    def _execute_select(self, action: RecordedAction) -> None:
        """Execute select action"""
        if action.selector and action.value:
            from selenium.webdriver.support.ui import Select
            element = self._find_element(action.selector)
            if element:
                select = Select(element)
                select.select_by_visible_text(action.value)
                print(f"  → Selected '{action.value}' from: {action.selector}")
    
    def _execute_scroll(self, action: RecordedAction) -> None:
        """Execute scroll action"""
        if action.x is not None and action.y is not None:
            self.driver.execute_script(f"window.scrollTo({action.x}, {action.y});")
            print(f"  → Scrolled to: ({action.x}, {action.y})")
    
    def _execute_wait(self, action: RecordedAction) -> None:
        """Execute wait action"""
        if action.value:
            duration = float(action.value)
            time.sleep(duration)
            print(f"  → Waited: {duration}s")
    
    def _execute_screenshot(self, action: RecordedAction) -> None:
        """Execute screenshot action"""
        filename = action.value or f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        self.driver.save_screenshot(filename)
        print(f"  → Screenshot saved: {filename}")
    
    def _execute_javascript(self, action: RecordedAction) -> None:
        """Execute JavaScript action"""
        if action.value:
            result = self.driver.execute_script(action.value)
            print(f"  → Executed JavaScript: {action.value[:50]}...")
            if result:
                print(f"     Result: {result}")
    
    def _find_element(self, selector: str, timeout: Optional[int] = None):
        """Find element using various strategies"""
        if timeout is None:
            timeout = self.wait_timeout

        if self.driver is None:
            raise ValueError("WebDriver instance is not set.")

        wait = WebDriverWait(self.driver, timeout)
        
        # Try different selector strategies
        strategies = [
            (By.ID, selector.replace('#', '')),
            (By.CLASS_NAME, selector.replace('.', '')),
            (By.CSS_SELECTOR, selector),
            (By.XPATH, selector),
            (By.NAME, selector),
        ]
        
        for by, value in strategies:
            try:
                element = wait.until(EC.presence_of_element_located((by, value)))
                return element
            except:
                continue
        
        raise NoSuchElementException(f"Could not find element: {selector}")
    
    def pause(self) -> None:
        """Pause playback"""
        self.is_paused = True
        print("⏸️ Playback paused")
    
    def resume(self) -> None:
        """Resume playback"""
        self.is_paused = False
        print("▶️ Playback resumed")
    
    def stop(self) -> None:
        """Stop playback"""
        self.is_playing = False
        self.is_paused = False
        print("⏹️ Playback stopped")
    
    def set_playback_speed(self, speed: float) -> None:
        """Set playback speed (1.0 = normal, 2.0 = 2x speed, 0.5 = half speed)"""
        self.playback_speed = max(0.1, min(speed, 10.0))
        print(f"⚡ Playback speed set to: {self.playback_speed}x")
    
    def get_progress(self) -> Dict[str, Any]:
        """Get current playback progress"""
        return {
            'current_step': self.current_step,
            'total_steps': len(self.actions),
            'progress_percent': (self.current_step / len(self.actions) * 100) if self.actions else 0,
            'is_playing': self.is_playing,
            'is_paused': self.is_paused
        }


class AdvancedAutomation:
    """Advanced automation features with conditional logic and loops"""
    
    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.variables: Dict[str, Any] = {}
    
    def execute_workflow(self, workflow: Dict[str, Any]) -> None:
        """Execute a complex workflow with conditions and loops"""
        steps = workflow.get('steps', [])
        
        for step in steps:
            step_type = step.get('type')
            
            if step_type == 'action':
                self._execute_step_action(step)
            elif step_type == 'condition':
                self._execute_step_condition(step)
            elif step_type == 'loop':
                self._execute_step_loop(step)
            elif step_type == 'wait_for':
                self._execute_step_wait_for(step)
            elif step_type == 'extract':
                self._execute_step_extract(step)
    
    def _execute_step_action(self, step: Dict[str, Any]) -> None:
        """Execute a simple action step"""
        action = step.get('action')
        params = step.get('params', {})
        
        if action == 'click':
            element = self.driver.find_element(By.CSS_SELECTOR, params['selector'])
            element.click()
        elif action == 'type':
            element = self.driver.find_element(By.CSS_SELECTOR, params['selector'])
            element.send_keys(params['text'])
        elif action == 'navigate':
            self.driver.get(params['url'])
    
    def _execute_step_condition(self, step: Dict[str, Any]) -> None:
        """Execute a conditional step"""
        condition = step.get('condition')
        if_true = step.get('if_true', [])
        if_false = step.get('if_false', [])
        
        # Evaluate condition
        if condition is not None:
            result = self._evaluate_condition(condition)
        else:
            result = False
        
        # Execute appropriate branch
        branch = if_true if result else if_false
        for sub_step in branch:
            self._execute_step_action(sub_step)
    
    def _execute_step_loop(self, step: Dict[str, Any]) -> None:
        """Execute a loop step"""
        iterations = step.get('iterations', 1)
        actions = step.get('actions', [])
        
        for i in range(iterations):
            self.variables['loop_index'] = i
            for action in actions:
                self._execute_step_action(action)
    
    def _execute_step_wait_for(self, step: Dict[str, Any]) -> None:
        """Wait for element or condition"""
        selector = step.get('selector')
        timeout = step.get('timeout', 10)
        
        if selector is None:
            raise ValueError("Selector must not be None for wait_for step.")
        wait = WebDriverWait(self.driver, timeout)
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
    
    def _execute_step_extract(self, step: Dict[str, Any]) -> None:
        """Extract data from page"""
        selector = step.get('selector')
        attribute = step.get('attribute', 'text')
        variable = step.get('variable')
        
        element = self.driver.find_element(By.CSS_SELECTOR, selector)
        
        if attribute == 'text':
            value = element.text
        else:
            value = element.get_attribute(attribute)
        
        if variable:
            self.variables[variable] = value
            print(f"📝 Extracted '{variable}' = '{value}'")
    
    def _evaluate_condition(self, condition: Dict[str, Any]) -> bool:
        """Evaluate a condition"""
        condition_type = condition.get('type')
        
        if condition_type == 'element_exists':
            selector = condition.get('selector')
            try:
                self.driver.find_element(By.CSS_SELECTOR, selector)
                return True
            except:
                return False
        elif condition_type == 'text_contains':
            selector = condition.get('selector')
            text = condition.get('text')
            element = self.driver.find_element(By.CSS_SELECTOR, selector)
            element_text = getattr(element, "text", None)
            if text is not None and element_text is not None:
                return text in element_text
            return False
        elif condition_type == 'variable_equals':
            variable = condition.get('variable')
            value = condition.get('value')
            if isinstance(variable, str):
                return self.variables.get(variable) == value
            return False
        
        return False
    
    def get_variables(self) -> Dict[str, Any]:
        """Get all stored variables"""
        return self.variables.copy()
    
    def set_variable(self, name: str, value: Any) -> None:
        """Set a variable"""
        self.variables[name] = value
