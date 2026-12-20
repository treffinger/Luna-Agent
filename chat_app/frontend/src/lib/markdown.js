import markdownit from "markdown-it";

const markdown = markdownit({ breaks: true, linkify: true }).disable("image");
markdown.linkify.set({ fuzzyLink: false });

markdown.renderer.rules.link_open = (tokens, index, options, env, renderer) => {
  tokens[index].attrSet("target", "_blank");
  tokens[index].attrSet("rel", "noopener noreferrer");
  return renderer.renderToken(tokens, index, options);
};

export function renderMarkdown(text) {
  return markdown.render(text);
}
