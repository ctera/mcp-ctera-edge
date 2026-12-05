import base64
import binascii
import mimetypes
from typing import Literal

from mcp.server.mcpserver import Context
from mcp.types import TextContent, EmbeddedResource, BlobResourceContents
from .common import mcp, with_session_refresh


DEFAULT_READ_MAX_BYTES = 50 * 1024 * 1024  # 50 MB


@mcp.tool()
@with_session_refresh
async def ctera_edge_who_am_i(ctx: Context) -> str:
    """
    Get the currently authenticated user information from the CTERA Edge Filer.
    
    Args:
        ctx: The MCP context containing the session information
        
    Returns:
        str: A formatted string showing the authenticated username
    """
    edge = ctx.request_context.lifespan_context.session
    session = await edge.api.get('/currentuser')
    username = session.username
    return f'Authenticated as {username}'


@mcp.tool()
@with_session_refresh
async def ctera_edge_list_dir(path: str, ctx: Context) -> list[dict]:
    """
    List the contents of a directory on the CTERA Edge Filer.
    
    Args:
        path: The directory path to list
        ctx: The MCP context containing the session information
        
    Returns:
        list[dict]: A list of dictionaries containing file/folder 
                   information with keys: path, name, is_dir, is_file,
                   created_at, last_modified, size
    """
    edge = ctx.request_context.lifespan_context.session
    iterator = edge.files.listdir(path)
    return [{
        'name': f.name,
        'path': f.path.relative,
        'last_modified': f.last_modified.isoformat(),
        'created_at': f.created_at.isoformat(),
        'is_dir': f.is_dir,
        'is_file': not f.is_dir,
        'extension': f.extension,
        'size': f.size
    } async for f in iterator]


@mcp.tool()
@with_session_refresh
async def ctera_edge_create_directory(path: str, ctx: Context) -> str:
    """
    Create a single directory on the CTERA Edge Filer.
    
    Args:
        path: The directory path to create
        ctx: The MCP context containing the session information
        
    Returns:
        str: Confirmation message indicating the directory was created
    """
    edge = ctx.request_context.lifespan_context.session
    await edge.files.mkdir(path)
    return f"Created: {path}"


@mcp.tool()
@with_session_refresh
async def ctera_edge_makedirs(path: str, ctx: Context) -> str:
    """
    Create a directory and all necessary parent directories on the 
    CTERA Edge Filer.
    
    Args:
        path: The directory path to create (including parent 
              directories)
        ctx: The MCP context containing the session information
        
    Returns:
        str: Confirmation message indicating the directory structure 
             was created
    """
    edge = ctx.request_context.lifespan_context.session
    await edge.files.makedirs(path)
    return f"Created: {path}"


@mcp.tool()
@with_session_refresh
async def ctera_edge_copy_item(
    source: str, 
    destination: str, 
    ctx: Context
) -> str:
    """
    Copy a file or directory from source to destination on the 
    CTERA Edge Filer.
    
    Args:
        source: The source path of the item to copy
        destination: The destination path where the item will be copied
        ctx: The MCP context containing the session information
        
    Returns:
        str: Confirmation message indicating the copy operation was 
             successful
    """
    edge = ctx.request_context.lifespan_context.session
    await edge.files.copy(source, destination)
    return f"Copied: {source} to: {destination}"


@mcp.tool()
@with_session_refresh
async def ctera_edge_move_item(
    source: str, 
    destination: str, 
    ctx: Context
) -> str:
    """
    Move a file or directory from source to destination on the 
    CTERA Edge Filer.
    
    Args:
        source: The source path of the item to move
        destination: The destination path where the item will be moved
        ctx: The MCP context containing the session information
        
    Returns:
        str: Confirmation message indicating the move operation was 
             successful
    """
    edge = ctx.request_context.lifespan_context.session
    await edge.files.move(source, destination)
    return f"Moved: {source} to: {destination}"


@mcp.tool()
@with_session_refresh
async def ctera_edge_delete_item(paths: list[str], ctx: Context) -> str:
    """
    Delete one or more files or directories on the CTERA Edge Filer.
    
    Args:
        paths: A list of file/directory paths to delete
        ctx: The MCP context containing the session information
        
    Returns:
        str: Confirmation message indicating the delete operation was 
             successful
    """
    edge = ctx.request_context.lifespan_context.session
    await edge.files.delete(*paths)
    return f"Deleted: {list(paths)}"


@mcp.tool()
@with_session_refresh
async def ctera_edge_upload_from_content(
    filepath: str,
    content: str,
    ctx: Context = None,
    encoding: Literal['text', 'base64'] = 'text'
) -> str:
    """
    Upload content directly to a file on the CTERA Edge Filer.

    Use encoding='text' for plain text files. For binary files (Office
    documents, PDFs, images, archives), base64-encode the file and pass
    encoding='base64' so the exact bytes are uploaded.

    Args:
        filepath: The destination file path on the Edge Filer
        content: The file content, as plain text or as a base64 string
        ctx: The MCP context containing the session information
        encoding: 'text' (default) uploads content as UTF-8 text;
            'base64' decodes content and uploads the resulting bytes

    Returns:
        str: Confirmation message with the uploaded file path and size
    """
    if encoding == 'base64':
        try:
            data = base64.b64decode(content, validate=True)
        except (binascii.Error, ValueError) as e:
            raise ValueError(f'content is not valid base64: {e}') from e
    else:
        data = content.encode('utf-8')

    edge = ctx.request_context.lifespan_context.session
    await edge.files.upload('', filepath, data)
    return f"Uploaded: {filepath} ({len(data)} bytes)"


@mcp.tool()
@with_session_refresh
async def ctera_edge_upload_file(
    path: str, 
    destination: str, 
    ctx: Context
) -> str:
    """
    Upload a local file to the CTERA Edge Filer.
    
    Args:
        path: The local file path to upload
        destination: The destination path on the Edge Filer
        ctx: The MCP context containing the session information
        
    Returns:
        str: Confirmation message indicating the upload was successful
    """
    edge = ctx.request_context.lifespan_context.session
    await edge.files.upload_file(path, destination)
    return f"Uploaded: {path} to: {destination}"


@mcp.tool()
@with_session_refresh
async def ctera_edge_download_file(
    path: str, 
    destination: str, 
    ctx: Context = None
) -> str:
    """
    Download a file from the CTERA Edge Filer to a local destination.
    
    Args:
        path: The file path on the Edge Filer to download
        destination: The local destination path where the file will be saved
        ctx: The MCP context containing the session information
        
    Returns:
        str: Confirmation message indicating the download was 
             successful
    """
    edge = ctx.request_context.lifespan_context.session
    await edge.files.download(path, destination=destination)
    return f"Downloaded: {path} to: {destination}"


@mcp.tool()
@with_session_refresh
async def ctera_edge_read_file(
    path: str, ctx: Context, max_bytes: int = DEFAULT_READ_MAX_BYTES
) -> TextContent | EmbeddedResource:
    """
    Read the contents of a file from the CTERA Edge Filer.

    Args:
        path: The file path on the Edge Filer to read
        ctx: The MCP context containing the session information
        max_bytes: Maximum number of bytes to read from the start of the
            file (default 50 MB). Larger files are truncated to this size.

    Returns:
        Text content for UTF-8 text files; otherwise an embedded
        resource with the file's bytes base64-encoded
    """
    if max_bytes <= 0:
        raise ValueError('max_bytes must be a positive number of bytes.')

    edge = ctx.request_context.lifespan_context.session
    handle = await edge.files.handle(path)

    # Read up to max_bytes
    buffer = bytearray()
    async for chunk in handle.a_iter_content():
        buffer.extend(chunk[:max_bytes - len(buffer)])
        if len(buffer) == max_bytes:
            break
    data = bytes(buffer)

    # Text files: return as plain text.
    try:
        return TextContent(type="text", text=data.decode("utf-8"))
    except UnicodeDecodeError:
        pass

    # Binary files
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    return EmbeddedResource(
        type="resource",
        resource=BlobResourceContents(
            uri=f"ctera-edge://{path}",
            mimeType=mime,
            blob=base64.b64encode(data).decode("ascii"),
        ),
    )
