"""
Request API Crawler for Airflow

"""

import requests
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class RequestAPICrawler:
    """Crawler để trích xuất data từ Request API."""
    
    def __init__(self, domain: str, access_token: str):
        self.base_url = f"https://request.{domain}/extapi/v1"
        self.access_token = access_token
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'RequestCrawler/1.0',
            'Accept': 'application/json'
        })
        
    def fetch_requests(
        self,
        group: Optional[str] = None,
        status: Optional[str] = None,
        created_from: Optional[str] = None,
        created_to: Optional[str] = None,
        page: int = 0
    ) -> Optional[Dict[str, Any]]:
        """Lấy danh sách requests từ API."""
        url = f"{self.base_url}/request/list"
        
        payload = {
            'access_token': self.access_token,
            'page': page
        }
        
        if group:
            payload['group'] = group
        if status:
            payload['status'] = status
        if created_from:
            payload['created_from'] = created_from
        if created_to:
            payload['created_to'] = created_to
        
        try:
            logger.info(f"Fetching page {page} with filters: {payload}")
            response = self.session.post(url, data=payload, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching data: {e}")
            raise
    
    def fetch_all_pages(self, **kwargs) -> List[Dict[str, Any]]:
        """Lấy tất cả các page từ API."""
        all_requests = []
        page = 0
        
        while True:
            response = self.fetch_requests(page=page, **kwargs)
            
            if not response:
                break
            
            if response.get('code') != 0:
                logger.warning(f"API error: {response.get('message')}")
                break
            
            requests_data = response.get('requests', [])
            if not requests_data:
                break
            
            all_requests.extend(requests_data)
            logger.info(f"Collected {len(requests_data)} requests from page {page}")
            
            total_items = response.get('total_items', 0)
            items_per_page = response.get('items_per_page', 0)
            
            if items_per_page > 0 and len(all_requests) >= total_items:
                break
            
            page += 1
        
        logger.info(f"Total requests collected: {len(all_requests)}")
        return all_requests
    
    def extract_essential_data(
        self, 
        requests_data: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Trích xuất dữ liệu quan trọng từ requests."""
        essential_data = []
        
        for req in requests_data:
            if not isinstance(req, dict):
                continue
            
            record = {
                'id': req.get('id'),
                'group_id': req.get('group_id'),
                'name': req.get('name'),
                'status': req.get('status'),
                'created_at': self._format_timestamp(req.get('since')),
                'updated_at': self._format_timestamp(req.get('last_update')),
                'deadline': self._format_timestamp(req.get('deadline')),
                'username': req.get('username'),
            }
            
            # Trích xuất form fields
            form_data = req.get('form', [])
            if form_data:
                for field in form_data:
                    if isinstance(field, dict):
                        field_name = field.get('name', field.get('id'))
                        field_value = field.get('value', '')
                        record[f"form_{field_name}"] = field_value
            
            # Trích xuất files
            files_data = req.get('files', [])
            if files_data:
                file_names = []
                file_urls = []
                
                for file in files_data:
                    if isinstance(file, dict):
                        file_names.append(file.get('name', ''))
                        file_urls.append(file.get('url', ''))
                
                record['file_names'] = ' | '.join(file_names) if file_names else ''
                record['file_urls'] = ' | '.join(file_urls) if file_urls else ''
                record['file_count'] = len(files_data)
            else:
                record['file_names'] = ''
                record['file_urls'] = ''
                record['file_count'] = 0
            
            essential_data.append(record)
        
        return essential_data
    
    def _format_timestamp(self, timestamp: Any) -> Optional[str]:
        """Chuyển đổi timestamp thành datetime string."""
        if not timestamp:
            return None
        
        try:
            ts = int(timestamp)
            dt = datetime.fromtimestamp(ts)
            return dt.strftime('%Y-%m-%d %H:%M:%S')
        except (ValueError, TypeError):
            return None
    
    def crawl_incremental(
        self,
        group_id: str,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Crawl incremental data.
        
        Args:
            group_id: Group ID
            from_date: Start date (dd/mm/YYYY)
            to_date: End date (dd/mm/YYYY)
            
        Returns:
            List of extracted data
        """
        logger.info(f"Crawling group {group_id} from {from_date} to {to_date}")
        
        raw_data = self.fetch_all_pages(
            group=group_id,
            created_from=from_date,
            created_to=to_date
        )
        
        essential_data = self.extract_essential_data(raw_data)
        
        logger.info(f"Extracted {len(essential_data)} records")
        return essential_data