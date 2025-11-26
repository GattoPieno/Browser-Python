"""
Workflow Engine - Chain multiple actions into workflows
"""
import json
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum

from .actions import AutomationAction, ActionResult, ActionType, ActionFactory


class WorkflowStatus(Enum):
    """Workflow execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


@dataclass
class WorkflowStep:
    """A single step in a workflow"""
    id: int
    action_type: ActionType
    action_params: Dict[str, Any]
    order: int
    name: str = ""
    description: str = ""
    continue_on_error: bool = False
    retry_count: int = 0
    retry_delay_seconds: int = 5
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['action_type'] = self.action_type.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WorkflowStep':
        """Create from dictionary"""
        if isinstance(data.get('action_type'), str):
            data['action_type'] = ActionType(data['action_type'])
        return cls(**data)


@dataclass
class WorkflowExecution:
    """Result of workflow execution"""
    workflow_id: int
    status: WorkflowStatus
    started_at: datetime
    completed_at: Optional[datetime] = None
    step_results: List[Dict[str, Any]] = None
    total_steps: int = 0
    completed_steps: int = 0
    failed_steps: int = 0
    error_message: Optional[str] = None
    
    def __post_init__(self):
        if self.step_results is None:
            self.step_results = []


class Workflow:
    """Workflow definition - chain of automation actions"""
    
    def __init__(
        self,
        workflow_id: Optional[int] = None,
        name: str = "",
        description: str = "",
        profile_ids: Optional[List[int]] = None
    ):
        self.id = workflow_id
        self.name = name
        self.description = description
        self.profile_ids = profile_ids or []
        self.steps: List[WorkflowStep] = []
        self.created_at = datetime.now()
    
    def add_step(
        self,
        action_type: ActionType,
        action_params: Dict[str, Any],
        name: str = "",
        continue_on_error: bool = False,
        retry_count: int = 0
    ) -> WorkflowStep:
        """Add a step to the workflow"""
        step = WorkflowStep(
            id=len(self.steps) + 1,
            action_type=action_type,
            action_params=action_params,
            order=len(self.steps),
            name=name or action_type.value,
            continue_on_error=continue_on_error,
            retry_count=retry_count
        )
        self.steps.append(step)
        return step
    
    def remove_step(self, step_id: int):
        """Remove a step"""
        self.steps = [s for s in self.steps if s.id != step_id]
        # Reorder
        for i, step in enumerate(self.steps):
            step.order = i
    
    def reorder_steps(self, step_ids: List[int]):
        """Reorder steps"""
        ordered_steps = []
        for step_id in step_ids:
            step = next((s for s in self.steps if s.id == step_id), None)
            if step:
                ordered_steps.append(step)
        
        self.steps = ordered_steps
        for i, step in enumerate(self.steps):
            step.order = i
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'profile_ids': self.profile_ids,
            'steps': [step.to_dict() for step in self.steps],
            'created_at': self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Workflow':
        """Create from dictionary"""
        workflow = cls(
            workflow_id=data.get('id'),
            name=data.get('name', ''),
            description=data.get('description', ''),
            profile_ids=data.get('profile_ids', [])
        )
        
        if 'created_at' in data:
            workflow.created_at = datetime.fromisoformat(data['created_at'])
        
        if 'steps' in data:
            workflow.steps = [WorkflowStep.from_dict(s) for s in data['steps']]
        
        return workflow


class WorkflowEngine:
    """Execute workflows with context management"""
    
    def __init__(self):
        self.workflows: Dict[int, Workflow] = {}
        self.executions: Dict[int, WorkflowExecution] = {}
        self._next_workflow_id = 1
        self._next_execution_id = 1
    
    def add_workflow(self, workflow: Workflow) -> int:
        """Add a workflow"""
        if workflow.id is None:
            workflow.id = self._next_workflow_id
            self._next_workflow_id += 1
        
        self.workflows[workflow.id] = workflow
        return workflow.id
    
    def get_workflow(self, workflow_id: int) -> Optional[Workflow]:
        """Get workflow by ID"""
        return self.workflows.get(workflow_id)
    
    def get_all_workflows(self) -> List[Workflow]:
        """Get all workflows"""
        return list(self.workflows.values())
    
    def delete_workflow(self, workflow_id: int):
        """Delete a workflow"""
        if workflow_id in self.workflows:
            del self.workflows[workflow_id]
    
    def execute_workflow(
        self,
        workflow_id: int,
        context: Dict[str, Any],
        pause_between_steps: int = 0
    ) -> WorkflowExecution:
        """Execute a workflow"""
        workflow = self.get_workflow(workflow_id)
        if not workflow:
            raise ValueError(f"Workflow {workflow_id} not found")
        
        # Create execution record
        execution = WorkflowExecution(
            workflow_id=workflow_id,
            status=WorkflowStatus.RUNNING,
            started_at=datetime.now(),
            total_steps=len(workflow.steps)
        )
        
        execution_id = self._next_execution_id
        self._next_execution_id += 1
        self.executions[execution_id] = execution
        
        print(f"▶️ Executing workflow: {workflow.name}")
        
        try:
            for step in workflow.steps:
                print(f"  Step {step.order + 1}/{len(workflow.steps)}: {step.name}")
                
                # Execute step with retries
                result = self._execute_step_with_retry(step, context)
                
                # Store result
                execution.step_results.append({
                    'step_id': step.id,
                    'step_name': step.name,
                    'success': result.success,
                    'message': result.message,
                    'error': result.error,
                    'duration': result.duration,
                    'timestamp': result.timestamp.isoformat()
                })
                
                if result.success:
                    execution.completed_steps += 1
                    print(f"    ✅ {result.message}")
                else:
                    execution.failed_steps += 1
                    print(f"    ❌ {result.message}")
                    
                    if not step.continue_on_error:
                        execution.status = WorkflowStatus.FAILED
                        execution.error_message = result.error
                        break
                
                # Pause between steps if specified
                if pause_between_steps > 0:
                    time.sleep(pause_between_steps)
            
            # Mark as completed if all steps processed
            if execution.status == WorkflowStatus.RUNNING:
                execution.status = WorkflowStatus.COMPLETED
                print(f"✅ Workflow completed: {workflow.name}")
            else:
                print(f"❌ Workflow failed: {workflow.name}")
            
        except Exception as e:
            execution.status = WorkflowStatus.FAILED
            execution.error_message = str(e)
            print(f"❌ Workflow error: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            execution.completed_at = datetime.now()
        
        return execution
    
    def _execute_step_with_retry(
        self,
        step: WorkflowStep,
        context: Dict[str, Any]
    ) -> ActionResult:
        """Execute step with retry logic"""
        attempts = 0
        max_attempts = step.retry_count + 1
        
        while attempts < max_attempts:
            try:
                # Create action
                action = ActionFactory.create_action(
                    step.action_type,
                    step.action_params
                )
                
                # Execute action
                start_time = time.time()
                result = action.execute(context)
                result.duration = time.time() - start_time
                
                if result.success or not step.retry_count:
                    return result
                
                # Retry on failure
                attempts += 1
                if attempts < max_attempts:
                    print(f"    ⚠️ Retrying step (attempt {attempts + 1}/{max_attempts})")
                    time.sleep(step.retry_delay_seconds)
                else:
                    return result
                    
            except Exception as e:
                attempts += 1
                if attempts >= max_attempts:
                    return ActionResult(
                        success=False,
                        message=f"Step failed after {attempts} attempts",
                        error=str(e)
                    )
                time.sleep(step.retry_delay_seconds)
        
        return ActionResult(
            success=False,
            message="Step failed",
            error="Max retries exceeded"
        )
    
    def get_execution(self, execution_id: int) -> Optional[WorkflowExecution]:
        """Get execution result"""
        return self.executions.get(execution_id)
    
    def get_workflow_executions(self, workflow_id: int) -> List[WorkflowExecution]:
        """Get all executions for a workflow"""
        return [
            ex for ex in self.executions.values()
            if ex.workflow_id == workflow_id
        ]
    
    def save_workflows_to_file(self, filepath: str):
        """Save all workflows to JSON file"""
        data = {
            'workflows': [w.to_dict() for w in self.workflows.values()]
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved {len(self.workflows)} workflows to {filepath}")
    
    def load_workflows_from_file(self, filepath: str):
        """Load workflows from JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for workflow_data in data.get('workflows', []):
            workflow = Workflow.from_dict(workflow_data)
            self.add_workflow(workflow)
        
        print(f"📂 Loaded {len(data.get('workflows', []))} workflows from {filepath}")
