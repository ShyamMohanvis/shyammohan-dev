import { liteUrl } from '../lib/routes';

export default function Credits() {
  return (
    <div className="lite">
      <header className="lite__head">
        <h1>Asset credits</h1>
        <a href={liteUrl}>Back to the portfolio</a>
      </header>
      <main>
        <section aria-labelledby="asset-models">
          <h2 id="asset-models">3D models and animation</h2>
          <ul>
            <li>The lead character is the “Business Man” model by <a href="https://poly.pizza/m/JFrLIKqvCH">Quaternius on Poly Pizza</a>, released under <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a> (public domain), with hair colour adapted for this site. If that model cannot load, a lighter stylised avatar from Quaternius’s Ultimate Animated Character Pack (CC0 1.0) is used instead.</li>
            <li>Supporting and team characters use CC0 models from Quaternius’s Ultimate Animated Character Pack, with adapted colors and animation clips.</li>
          </ul>
        </section>
        <section aria-labelledby="asset-type">
          <h2 id="asset-type">Typography and project imagery</h2>
          <p>Fraunces and Hanken Grotesk are distributed under the SIL Open Font License. Project images come from Shyam’s repositories and portfolio materials.</p>
        </section>
        <section aria-labelledby="sand3d">
          <h2 id="sand3d">Sand3D scene props</h2>
          <ul>
            <li><a href="https://huggingface.co/datasets/Sandflow/sand3d-nature/blob/740f8e5971174df9652935adca632b113180302e/usda/0000/nature-22b4e35373d64e237fc7.usda">Potted snake plant</a> by Sandflow. Converted from USDA to GLB, resized, and simplified.</li>
            <li><a href="https://huggingface.co/datasets/Sandflow/sand3d-objaverse/blob/92dd5858c177734782734c20f20b2de522b229bf/usda/0009/objaverse-2eec0b2d47f94db38ea31e8c3d2aab07.usda">Street bench</a> by Sandflow, adapted from <a href="https://sketchfab.com/3d-models/2eec0b2d47f94db38ea31e8c3d2aab07">Bench – street furniture</a> by sinnervoncrawsz. Converted from USDA to GLB, resized, and simplified.</li>
          </ul>
          <p>Both props use the <a href="https://creativecommons.org/licenses/by/4.0/">Creative Commons Attribution 4.0 International license</a>.</p>
        </section>
      </main>
    </div>
  );
}
