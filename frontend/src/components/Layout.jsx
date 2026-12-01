import Footer from "./Footer";
import Navbar from "./Navbar";

function Layout({ children, onMenu }) {
  return (
    <div className="app">
      <Navbar onMenu={onMenu} />
      <main>{children}</main>
      <Footer />
    </div>
  );
}

export default Layout;
