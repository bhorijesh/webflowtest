#!/usr/bin/env python3
"""
Webflow API Client

This script demonstrates how to use the access token obtained from the OAuth flow
to make API calls to the Webflow API.
"""

import requests
import json
from typing import Dict, List, Optional

class WebflowClient:
    """Simple Webflow API client"""
    
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = "https://api.webflow.com/v2"
        self.headers = {
            'Authorization': f'Bearer {access_token}',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        }
    
    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict:
        """Make a request to the Webflow API"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method.upper() == 'GET':
                response = requests.get(url, headers=self.headers)
            elif method.upper() == 'POST':
                response = requests.post(url, headers=self.headers, json=data)
            elif method.upper() == 'PUT':
                response = requests.put(url, headers=self.headers, json=data)
            elif method.upper() == 'PATCH':
                response = requests.patch(url, headers=self.headers, json=data)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, headers=self.headers)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json() if response.content else {}
            
        except requests.exceptions.HTTPError as e:
            print(f"HTTP Error: {e}")
            print(f"Response: {response.text}")
            raise
        except requests.exceptions.RequestException as e:
            print(f"Request Error: {e}")
            raise
    
    def get_sites(self) -> List[Dict]:
        """Get all sites accessible to the authenticated user"""
        response = self._make_request('GET', '/sites')
        return response.get('sites', [])
    
    def get_site(self, site_id: str) -> Dict:
        """Get details for a specific site"""
        return self._make_request('GET', f'/sites/{site_id}')
    
    def get_collections(self, site_id: str) -> List[Dict]:
        """Get all collections for a site"""
        response = self._make_request('GET', f'/sites/{site_id}/collections')
        return response.get('collections', [])
    
    def get_collection(self, collection_id: str) -> Dict:
        """Get details for a specific collection"""
        return self._make_request('GET', f'/collections/{collection_id}')
    
    def get_collection_items(self, collection_id: str, limit: int = 100, offset: int = 0) -> List[Dict]:
        """Get items from a collection"""
        endpoint = f'/collections/{collection_id}/items?limit={limit}&offset={offset}'
        response = self._make_request('GET', endpoint)
        return response.get('items', [])
    
    def create_collection_item(self, collection_id: str, item_data: Dict) -> Dict:
        """Create a new item in a collection"""
        data = {
            'isArchived': False,
            'isDraft': False,
            'fieldData': item_data
        }
        return self._make_request('POST', f'/collections/{collection_id}/items', data)
    
    def update_collection_item(self, collection_id: str, item_id: str, item_data: Dict) -> Dict:
        """Update an existing collection item"""
        data = {
            'isArchived': False,
            'isDraft': False,
            'fieldData': item_data
        }
        return self._make_request('PATCH', f'/collections/{collection_id}/items/{item_id}', data)
    
    def delete_collection_item(self, collection_id: str, item_id: str) -> Dict:
        """Delete a collection item"""
        return self._make_request('DELETE', f'/collections/{collection_id}/items/{item_id}')
    
    def publish_site(self, site_id: str, domain_names: Optional[List[str]] = None) -> Dict:
        """Publish a site to specified domains"""
        data = {}
        if domain_names:
            data['publishToWebflowSubdomain'] = True
            data['domains'] = domain_names
        
        return self._make_request('POST', f'/sites/{site_id}/publish', data)

def main():
    """Example usage of the Webflow client"""
    
    # You would get this token from the OAuth flow
    # For demo purposes, we'll show how to use it
    ACCESS_TOKEN = input("Enter your Webflow access token: ").strip()
    
    if not ACCESS_TOKEN:
        print("No access token provided. Run webflow_oauth.py first to get a token.")
        return
    
    try:
        # Initialize the client
        client = WebflowClient(ACCESS_TOKEN)
        
        # Get all sites
        print("🌐 Fetching sites...")
        sites = client.get_sites()
        
        if not sites:
            print("No sites found. Make sure your token has the correct permissions.")
            return
        
        print(f"Found {len(sites)} site(s):")
        for i, site in enumerate(sites):
            print(f"  {i+1}. {site['displayName']} (ID: {site['id']})")
        
        # Select a site to work with
        if len(sites) == 1:
            selected_site = sites[0]
        else:
            site_index = int(input(f"\nSelect a site (1-{len(sites)}): ")) - 1
            selected_site = sites[site_index]
        
        site_id = selected_site['id']
        print(f"\n📋 Working with site: {selected_site['displayName']}")
        
        # Get site details
        site_details = client.get_site(site_id)
        print(f"Site URL: {site_details.get('shortName', 'N/A')}.webflow.io")
        
        # Get collections
        print("\n📚 Fetching collections...")
        collections = client.get_collections(site_id)
        
        if collections:
            print(f"Found {len(collections)} collection(s):")
            for collection in collections:
                print(f"  - {collection['displayName']} (ID: {collection['id']})")
                
                # Get items from this collection (first 5)
                items = client.get_collection_items(collection['id'], limit=5)
                print(f"    Items: {len(items)} (showing first 5)")
                
                for item in items[:3]:  # Show first 3 items
                    name = item.get('fieldData', {}).get('name', 'Unnamed')
                    print(f"      - {name}")
        else:
            print("No collections found in this site.")
        
        print("\n✅ API test completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == '__main__':
    main()
