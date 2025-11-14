"""
Google ドライブにファイルをアップロードするプログラム

使い方：
    python drive_upload.py
"""

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import os
import json

# ★ここを変更★
CREDENTIALS_FILE = 'credentials.json'  # OAuth認証用のクライアントIDファイル
FOLDER_ID = None  # マイドライブのルートにアップロード（フォルダ指定なし）


def upload_file(file_path):
    """
    ファイルをGoogle Driveにアップロードする
    
    引数:
        file_path: アップロードするファイルのパス
    """
    # ファイルが存在するか確認
    if not os.path.exists(file_path):
        print(f"❌ エラー: ファイル '{file_path}' が見つかりません")
        return None
    
    # credentials.json があるか確認
    if not os.path.exists(CREDENTIALS_FILE):
        print(f"❌ エラー: '{CREDENTIALS_FILE}' が見つかりません")
        print("このプログラムと同じフォルダーに配置してください")
        return None
    
    print("=" * 60)
    print("📤 Google ドライブにアップロード中...")
    print("=" * 60)
    
    try:
        # Google Drive に接続（OAuth認証）
        SCOPES = ['https://www.googleapis.com/auth/drive.file']
        
        creds = None
        # token.json に保存された認証情報があれば読み込む
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        
        # 認証情報がないか、期限切れの場合
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("🔄 認証情報を更新しています...")
                creds.refresh(Request())
            else:
                print("🌐 ブラウザが開きます。Googleアカウントでログインしてください...")
                print()
                flow = InstalledAppFlow.from_client_secrets_file(
                    CREDENTIALS_FILE, SCOPES)
                creds = flow.run_local_server(port=0)
            
            # 認証情報を保存（次回から自動ログイン）
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
            print("✅ ログインに成功しました！")
            print()
        
        service = build('drive', 'v3', credentials=creds)
        
        # ファイル名を取得
        file_name = os.path.basename(file_path)
        print(f"📄 ファイル名: {file_name}")
        
        # アップロードするファイルの情報
        file_metadata = {'name': file_name}
        
        # フォルダーIDが指定されていれば追加
        if FOLDER_ID:
            file_metadata['parents'] = [FOLDER_ID]
            print(f"📁 アップロード先: 指定したフォルダー")
        else:
            print(f"📁 アップロード先: マイドライブ（ルート）")
        
        print("⏳ アップロード中...")
        
        # ファイルをアップロード
        media = MediaFileUpload(file_path, resumable=True)
        file = service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id, name, size, createdTime'
        ).execute()
        
        # 成功メッセージ
        print()
        print("=" * 60)
        print("✅ アップロード成功！")
        print("=" * 60)
        print(f"📄 ファイル名: {file.get('name')}")
        print(f"🆔 ファイルID: {file.get('id')}")
        
        if 'size' in file:
            size_mb = int(file.get('size')) / (1024 * 1024)
            print(f"📏 サイズ: {size_mb:.2f} MB")
        
        print(f"🔗 リンク: https://drive.google.com/file/d/{file.get('id')}/view")
        print("=" * 60)
        
        return file
    
    except Exception as e:
        print()
        print("=" * 60)
        print(f"❌ エラーが発生しました: {e}")
        print("=" * 60)
        return None


def main():
    """
    メインプログラム
    """
    print("=" * 60)
    print("📤 Google ドライブ ファイルアップロード")
    print("=" * 60)
    print()
    
    # アップロードするファイルを入力
    file_path = input("アップロードしたいファイルのパスを入力: ").strip()
    
    # 引用符を削除（ファイルをドラッグ&ドロップした場合に備えて）
    file_path = file_path.strip('"').strip("'")
    
    print()
    
    # アップロード実行
    upload_file(file_path)


if __name__ == '__main__':
    main()

