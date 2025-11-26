"""
Profile Automation - Automated profile management operations
"""
from typing import List, Dict, Any, Optional, TYPE_CHECKING
from datetime import datetime, timedelta
import random
import string

if TYPE_CHECKING:
    from database.db import Database


class ProfileAutomation:
    """Automated profile management operations"""
    
    def __init__(self, db: 'Database', profile_manager: Any) -> None:
        self.db = db
        self.profile_manager = profile_manager
    
    def create_bulk_profiles(
        self,
        count: int,
        name_prefix: str = "Auto",
        use_proxy: bool = False,
        proxy_ids: Optional[List[int]] = None,
        randomize_fingerprint: bool = True
    ) -> List[int]:
        """Create multiple profiles automatically"""
        profile_ids: List[int] = []
        
        print(f"🔄 Creating {count} profiles...")
        
        for i in range(count):
            try:
                # Generate profile name
                profile_name = f"{name_prefix}_{i+1}_{self._generate_random_string(6)}"
                
                # Get proxy if specified
                proxy_id: Optional[int] = None
                if use_proxy and proxy_ids:
                    proxy_id = random.choice(proxy_ids)
                
                # Create profile data
                profile_data: Dict[str, Any] = {
                    'name': profile_name,
                    'notes': f'Auto-created on {datetime.now().strftime("%Y-%m-%d %H:%M")}',
                    'proxy_id': proxy_id
                }
                
                # Add randomized fingerprint
                if randomize_fingerprint:
                    from utils import fingerprint
                    metadata: Dict[str, Any] = fingerprint.generate_fingerprint()  # type: ignore
                    profile_data['metadata'] = metadata
                
                # Create profile
                profile_id: int = self.db.create_profile(profile_data)  # type: ignore
                profile_ids.append(profile_id)  # type: ignore
                
                print(f"  ✅ Created profile: {profile_name} (ID: {profile_id})")
                
            except Exception as e:
                print(f"  ❌ Failed to create profile {i+1}: {e}")
        
        print(f"✅ Created {len(profile_ids)}/{count} profiles")
        return profile_ids
    
    def rotate_proxies(
        self,
        profile_ids: Optional[List[int]] = None,
        proxy_ids: Optional[List[int]] = None
    ) -> Dict[str, Any]:
        """Rotate proxies for profiles"""
        if not proxy_ids:
            # Get all active proxies
            proxies: List[Dict[str, Any]] = self.db.get_proxies()  # type: ignore
            proxy_ids = [p['id'] for p in proxies if p.get('is_active')]
        
        if not proxy_ids:
            return {
                'success': False,
                'message': 'No active proxies available',
                'updated': 0
            }
        
        # Get profiles to update
        if profile_ids is None:
            profiles: List[Dict[str, Any]] = self.db.get_profiles()  # type: ignore
        else:
            profiles = [self.db.get_profile(pid) for pid in profile_ids]  # type: ignore
            profiles = [p for p in profiles if p]
        
        updated_count = 0
        
        print(f"🔄 Rotating proxies for {len(profiles)} profiles...")
        
        for profile in profiles:
            try:
                # Assign random proxy
                new_proxy_id = random.choice(proxy_ids)
                
                self.db.update_profile(profile['id'], {  # type: ignore
                    'proxy_id': new_proxy_id
                })
                
                updated_count += 1
                print(f"  ✅ Updated profile {profile['name']} with proxy {new_proxy_id}")
                
            except Exception as e:
                print(f"  ❌ Failed to update profile {profile['id']}: {e}")
        
        return {
            'success': True,
            'message': f'Updated {updated_count} profiles',
            'updated': updated_count,
            'total': len(profiles)
        }
    
    def refresh_fingerprints(
        self,
        profile_ids: Optional[List[int]] = None,
        preserve_settings: bool = True
    ) -> Dict[str, Any]:
        """Refresh fingerprints for profiles"""
        from utils import fingerprint
        
        # Get profiles to update
        if profile_ids is None:
            profiles: List[Dict[str, Any]] = self.db.get_profiles()  # type: ignore
        else:
            profiles = [self.db.get_profile(pid) for pid in profile_ids]  # type: ignore
            profiles = [p for p in profiles if p]
        
        updated_count = 0
        
        print(f"🔄 Refreshing fingerprints for {len(profiles)} profiles...")
        
        for profile in profiles:
            try:
                # Generate new fingerprint
                new_metadata: Dict[str, Any] = fingerprint.generate_fingerprint()  # type: ignore
                
                # Preserve some settings if specified
                if preserve_settings and profile.get('metadata'):
                    import json
                    old_metadata: Dict[str, Any] = json.loads(profile['metadata']) if isinstance(profile['metadata'], str) else profile['metadata']  # type: ignore
                    
                    # Keep timezone, languages if set
                    for key in ['timezone', 'languages']:
                        if old_metadata.get(key):
                            new_metadata[key] = old_metadata[key]
                
                self.db.update_profile(profile['id'], {  # type: ignore
                    'metadata': new_metadata
                })
                
                updated_count += 1
                print(f"  ✅ Refreshed fingerprint for {profile['name']}")
                
            except Exception as e:
                print(f"  ❌ Failed to refresh profile {profile['id']}: {e}")
        
        return {
            'success': True,
            'message': f'Refreshed {updated_count} profiles',
            'updated': updated_count,
            'total': len(profiles)
        }
    
    def cleanup_old_profiles(
        self,
        days_inactive: int = 30,
        dry_run: bool = False
    ) -> Dict[str, Any]:
        """Delete profiles that haven't been used in X days"""
        cutoff_date = datetime.now() - timedelta(days=days_inactive)
        
        profiles: List[Dict[str, Any]] = self.db.get_profiles()  # type: ignore
        profiles_to_delete: List[Dict[str, Any]] = []
        
        for profile in profiles:
            last_used = profile.get('last_used')
            if last_used:
                if isinstance(last_used, str):
                    last_used = datetime.fromisoformat(last_used)
                
                if last_used < cutoff_date:
                    profiles_to_delete.append(profile)
        
        if dry_run:
            return {
                'success': True,
                'message': f'Found {len(profiles_to_delete)} profiles to delete',
                'profiles': [p['name'] for p in profiles_to_delete],
                'dry_run': True
            }
        
        deleted_count = 0
        
        print(f"🗑️ Deleting {len(profiles_to_delete)} inactive profiles...")
        
        for profile in profiles_to_delete:
            try:
                self.db.delete_profile(profile['id'])  # type: ignore
                deleted_count += 1
                print(f"  ✅ Deleted profile: {profile['name']}")
            except Exception as e:
                print(f"  ❌ Failed to delete profile {profile['id']}: {e}")
        
        return {
            'success': True,
            'message': f'Deleted {deleted_count} profiles',
            'deleted': deleted_count,
            'total': len(profiles_to_delete)
        }
    
    def export_profiles_batch(
        self,
        profile_ids: List[int],
        export_dir: str
    ) -> Dict[str, Any]:
        """Export multiple profiles"""
        from pathlib import Path
        import json
        
        export_path = Path(export_dir)
        export_path.mkdir(parents=True, exist_ok=True)
        
        exported_count = 0
        
        print(f"📦 Exporting {len(profile_ids)} profiles...")
        
        for profile_id in profile_ids:
            try:
                profile: Optional[Dict[str, Any]] = self.db.get_profile(profile_id)  # type: ignore
                if not profile:
                    continue
                
                # Export profile data
                filename = f"profile_{profile_id}_{profile['name']}.json"
                filepath = export_path / filename
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(profile, f, indent=2, ensure_ascii=False, default=str)
                
                exported_count += 1
                print(f"  ✅ Exported: {profile['name']}")
                
            except Exception as e:
                print(f"  ❌ Failed to export profile {profile_id}: {e}")
        
        return {
            'success': True,
            'message': f'Exported {exported_count} profiles',
            'exported': exported_count,
            'total': len(profile_ids),
            'export_dir': str(export_path)
        }
    
    def import_profiles_batch(
        self,
        import_dir: str,
        overwrite: bool = False
    ) -> Dict[str, Any]:
        """Import multiple profiles"""
        from pathlib import Path
        import json
        
        import_path = Path(import_dir)
        if not import_path.exists():
            return {
                'success': False,
                'message': 'Import directory not found',
                'imported': 0
            }
        
        json_files = list(import_path.glob('*.json'))
        imported_count = 0
        
        print(f"📂 Importing profiles from {import_dir}...")
        
        for filepath in json_files:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    profile_data = json.load(f)
                
                # Remove ID to create new profile
                if 'id' in profile_data and not overwrite:
                    profile_data.pop('id')
                
                # Create profile
                profile_id = self.db.create_profile(profile_data)  # type: ignore
                imported_count += 1
                print(f"  ✅ Imported: {profile_data.get('name', 'Unknown')}")
                
            except Exception as e:
                print(f"  ❌ Failed to import {filepath.name}: {e}")
        
        return {
            'success': True,
            'message': f'Imported {imported_count} profiles',
            'imported': imported_count,
            'total': len(json_files)
        }
    
    def test_all_proxies(self) -> Dict[str, Any]:
        """Test all proxies in database"""
        from .actions import TestProxyAction
        
        proxies: List[Dict[str, Any]] = self.db.get_proxies()  # type: ignore
        
        results: Dict[str, Any] = {
            'working': [],
            'failed': [],
            'total': len(proxies)
        }
        
        print(f"🔍 Testing {len(proxies)} proxies...")
        
        for proxy in proxies:
            try:
                action = TestProxyAction(proxy['id'])
                result = action.execute({'db': self.db})
                
                if result.success:
                    results['working'].append({
                        'id': proxy['id'],
                        'host': proxy['host'],
                        'response_time': result.duration
                    })
                    print(f"  ✅ Proxy {proxy['host']}:{proxy['port']} - OK")
                else:
                    results['failed'].append({
                        'id': proxy['id'],
                        'host': proxy['host'],
                        'error': result.error
                    })
                    print(f"  ❌ Proxy {proxy['host']}:{proxy['port']} - FAILED")
                    
            except Exception as e:
                results['failed'].append({
                    'id': proxy['id'],
                    'host': proxy['host'],
                    'error': str(e)
                })
                print(f"  ❌ Proxy {proxy['host']}:{proxy['port']} - ERROR: {e}")
        
        return results
    
    @staticmethod
    def _generate_random_string(length: int) -> str:
        """Generate random string"""
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
