from chunker import chunk_pages
from embedder import embed_chunks
from pdfReader import read_pdf
from vectorStore import store_in_pinecone

FILE_PATH = "./file.pdf"

pages = read_pdf(FILE_PATH)

chunks = chunk_pages(pages)

embeddings = embed_chunks(chunks)

response = store_in_pinecone(chunks, embeddings, "")